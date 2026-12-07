from copy import deepcopy
from unittest import mock

from problem.models import Problem, ProblemTag
from utils.api.tests import APITestCase
from .models import Submission

DEFAULT_PROBLEM_DATA = {"_id": "A-110", "title": "test", "description": "<p>test</p>", "input_description": "test",
                        "output_description": "test", "time_limit": 1000, "memory_limit": 256, "difficulty": "Low",
                        "visible": True, "tags": ["test"], "languages": ["C", "C++", "Java", "Python2"], "template": {},
                        "samples": [{"input": "test", "output": "test"}], "spj": False, "spj_language": "C",
                        "spj_code": "", "test_case_id": "499b26290cc7994e0b497212e842ea85",
                        "test_case_score": [{"output_name": "1.out", "input_name": "1.in", "output_size": 0,
                                             "stripped_output_md5": "d41d8cd98f00b204e9800998ecf8427e",
                                             "input_size": 0, "score": 0}],
                        "rule_type": "ACM", "hint": "<p>test</p>", "source": "test"}

DEFAULT_SUBMISSION_DATA = {
    "problem_id": "1",
    "user_id": 1,
    "username": "test",
    "code": "xxxxxxxxxxxxxx",
    "result": -2,
    "info": {},
    "language": "C",
    "statistic_info": {}
}


# todo contest submission


class SubmissionPrepare(APITestCase):
    def _create_problem_and_submission(self):
        user = self.create_admin("test", "test123", login=False)
        problem_data = deepcopy(DEFAULT_PROBLEM_DATA)
        tags = problem_data.pop("tags")
        problem_data["created_by"] = user
        self.problem = Problem.objects.create(**problem_data)
        for tag in tags:
            tag = ProblemTag.objects.create(name=tag)
            self.problem.tags.add(tag)
        self.problem.save()
        self.submission_data = deepcopy(DEFAULT_SUBMISSION_DATA)
        self.submission_data["problem_id"] = self.problem.id
        self.submission = Submission.objects.create(**self.submission_data)


class SubmissionListTest(SubmissionPrepare):
    def setUp(self):
        self._create_problem_and_submission()
        self.create_user("123", "345")
        self.url = self.reverse("submission_list_api")

    def test_get_submission_list(self):
        resp = self.client.get(self.url, data={"limit": "10"})
        self.assertSuccess(resp)


@mock.patch("submission.views.oj.judge_task.send")
class SubmissionAPITest(SubmissionPrepare):
    def setUp(self):
        self._create_problem_and_submission()
        self.user = self.create_user("123", "test123")
        self.url = self.reverse("submission_api")

    def test_create_submission(self, judge_task):
        resp = self.client.post(self.url, self.submission_data)
        self.assertSuccess(resp)
        judge_task.assert_called()

    def test_create_submission_with_wrong_language(self, judge_task):
        self.submission_data.update({"language": "Python3"})
        resp = self.client.post(self.url, self.submission_data)
        self.assertFailed(resp)
        self.assertDictEqual(resp.data, {"error": "error",
                                         "data": "Python3 is not allowed in the problem"})
        judge_task.assert_not_called()


class JudgePathSanitizeTest(SubmissionPrepare):
    ERR = ("/judger/run/3f2a9c1e-77b0-4d1c-9a3b-1f2e3d4c5b6a/main.c: In function 'main':\n"
           "/judger/run/3f2a9c1e-77b0-4d1c-9a3b-1f2e3d4c5b6a/main.c:1:23: error: expected ';' before '}' token")

    def test_clean_judge_paths(self):
        from .sanitize import clean_judge_paths
        cleaned = clean_judge_paths(self.ERR)
        self.assertNotIn("/judger/", cleaned)
        self.assertTrue(cleaned.startswith("main.c: In function 'main':"))
        self.assertIn("main.c:1:23: error", cleaned)
        self.assertEqual(clean_judge_paths("/judger/spj/abc123/spj-1.cpp:3: x"), "spj-1.cpp:3: x")
        self.assertIsNone(clean_judge_paths(None))

    def test_serializers_hide_paths_of_stored_submissions(self):
        from .serializers import SubmissionModelSerializer, SubmissionSafeModelSerializer
        self._create_problem_and_submission()
        self.submission.statistic_info = {"err_info": self.ERR, "score": 0}
        self.submission.save()
        for serializer in (SubmissionModelSerializer, SubmissionSafeModelSerializer):
            info = serializer(self.submission).data["statistic_info"]
            self.assertNotIn("/judger/", info["err_info"])
            self.assertEqual(info["score"], 0)
        # Lo guardado no se altera; solo lo que se muestra.
        self.submission.refresh_from_db()
        self.assertIn("/judger/run/", self.submission.statistic_info["err_info"])


class GoCompileMessageTest(SubmissionPrepare):
    def test_hides_go_install_paths(self):
        from .sanitize import clean_judge_paths
        err = ("# command-line-arguments\n"
               '/judger/run/abc/main.go:3:2: "fmt" imported and not used\n'
               "/usr/lib/go-1.22/src/fmt/print.go:10: note")
        cleaned = clean_judge_paths(err)
        self.assertNotIn("/usr/lib/go", cleaned)
        self.assertNotIn("/judger/", cleaned)
        self.assertIn("main.go:3:2", cleaned)

    def test_killed_compiler_gets_friendly_message(self):
        from .sanitize import clean_judge_paths, KILLED_MESSAGE
        err = "go: error obtaining buildID for go tool compile: signal: killed"
        self.assertEqual(clean_judge_paths(err), KILLED_MESSAGE)


class MemoryLimitVerdictTest(SubmissionPrepare):
    def test_tle_or_re_over_memory_becomes_mle(self):
        from judge.dispatcher import JudgeDispatcher
        from .models import JudgeStatus
        dispatcher = JudgeDispatcher.__new__(JudgeDispatcher)
        dispatcher.problem = type("P", (), {"memory_limit": 256})()
        limit = 256 * 1024 * 1024
        data = [
            {"result": JudgeStatus.ACCEPTED, "memory": 1024},
            {"result": JudgeStatus.REAL_TIME_LIMIT_EXCEEDED, "memory": limit + 1},
            {"result": JudgeStatus.RUNTIME_ERROR, "memory": limit},
            {"result": JudgeStatus.CPU_TIME_LIMIT_EXCEEDED, "memory": 4096},
            {"result": JudgeStatus.WRONG_ANSWER, "memory": limit * 2},
        ]
        dispatcher._reclassify_memory_limit(data)
        self.assertEqual([c["result"] for c in data], [
            JudgeStatus.ACCEPTED, JudgeStatus.MEMORY_LIMIT_EXCEEDED, JudgeStatus.MEMORY_LIMIT_EXCEEDED,
            JudgeStatus.CPU_TIME_LIMIT_EXCEEDED, JudgeStatus.WRONG_ANSWER])
