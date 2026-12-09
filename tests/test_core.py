import unittest

from agents.router import route_request
from services.coach import demo_response
from services.profile import default_profile


class RouterTests(unittest.TestCase):
    def test_routes_career_question(self):
        self.assertEqual(route_request("我想找 AI 产品经理实习，如何优化简历？")["key"], "career")

    def test_routes_learning_question(self):
        self.assertEqual(route_request("帮我制定 Python 和英语学习计划")["key"], "learning")

    def test_routes_ai_question(self):
        self.assertEqual(route_request("我想用 RAG 搭建 AI Agent 知识库")["key"], "ai")

    def test_routes_business_question(self):
        self.assertEqual(route_request("我想做电商创业，验证商业模式和用户需求")["key"], "business")

    def test_manual_route_overrides_keywords(self):
        self.assertEqual(route_request("我想做 AI 项目", "职业发展专家")["key"], "career")


class DemoResponseTests(unittest.TestCase):
    def test_demo_response_contains_actionable_sections(self):
        agent = route_request("我想用 Python 做一个 Agent 项目")
        output = demo_response("我想用 Python 做一个 Agent 项目", default_profile(), agent)
        self.assertIn("核心判断", output)
        self.assertIn("验收标准", output)
        self.assertIn("Demo 演示输出", output)


if __name__ == "__main__":
    unittest.main()
