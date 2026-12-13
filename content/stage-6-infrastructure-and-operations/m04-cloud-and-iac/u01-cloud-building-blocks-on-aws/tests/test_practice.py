import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class IpInSubnet(unittest.TestCase):
    def test_membership(self):
        self.assertIs(practice.ip_in_subnet("10.0.1.42", "10.0.1.0/24"), True)
        self.assertIs(practice.ip_in_subnet("10.0.2.42", "10.0.1.0/24"), False)
        self.assertIs(practice.ip_in_subnet("192.168.1.5", "0.0.0.0/0"), True)


class EvaluateIam(unittest.TestCase):
    def test_explicit_deny_overrides_allow(self):
        stmts = [
            {"effect": "Allow", "actions": ["s3:*"], "resources": ["arn:aws:s3:::app/*"]},
            {"effect": "Deny", "actions": ["s3:DeleteObject"], "resources": ["*"]},
        ]
        self.assertEqual(practice.evaluate_iam(stmts, "s3:GetObject", "arn:aws:s3:::app/a.txt"), "allow")
        self.assertEqual(practice.evaluate_iam(stmts, "s3:DeleteObject", "arn:aws:s3:::app/a.txt"), "deny")

    def test_implicit_deny(self):
        stmts = [{"effect": "Allow", "actions": ["s3:GetObject"], "resources": ["arn:aws:s3:::app/*"]}]
        self.assertEqual(practice.evaluate_iam(stmts, "ec2:RunInstances", "*"), "deny")
        self.assertEqual(practice.evaluate_iam([], "s3:GetObject", "*"), "deny")


class SecurityGroupAllows(unittest.TestCase):
    def test_ingress_matching(self):
        rules = [
            {"protocol": "tcp", "from_port": 443, "to_port": 443, "source_cidr": "0.0.0.0/0"},
            {"protocol": "tcp", "from_port": 5432, "to_port": 5432, "source_cidr": "10.0.0.0/16"},
        ]
        self.assertIs(practice.security_group_allows(rules, "tcp", 443, "203.0.113.5"), True)
        self.assertIs(practice.security_group_allows(rules, "tcp", 5432, "10.0.4.10"), True)
        self.assertIs(practice.security_group_allows(rules, "tcp", 5432, "203.0.113.5"), False)
        self.assertIs(practice.security_group_allows(rules, "udp", 443, "203.0.113.5"), False)
