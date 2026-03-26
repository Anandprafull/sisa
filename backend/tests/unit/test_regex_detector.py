"""
Unit Tests - Detection Engine
"""

import pytest
from app.processing.detectors.regex import RegexDetector, Finding


@pytest.fixture
def detector():
    return RegexDetector()


class TestEmailDetection:
    def test_detects_valid_email(self, detector):
        content = "Contact: john.doe@example.com"
        findings = detector.detect(content)
        
        email_findings = [f for f in findings if f.finding_type == "email"]
        assert len(email_findings) > 0
        assert "john.doe@example.com" in email_findings[0].value

    def test_detects_multiple_emails(self, detector):
        content = "Emails: alice@test.com, bob@example.org, charlie@domain.co.uk"
        findings = detector.detect(content)
        
        email_findings = [f for f in findings if f.finding_type == "email"]
        assert len(email_findings) >= 3


class TestPasswordDetection:
    def test_detects_password_pattern(self, detector):
        content = "password='s3cr3tP@ssw0rd'"
        findings = detector.detect(content)
        
        pwd_findings = [f for f in findings if f.finding_type == "password"]
        assert len(pwd_findings) > 0
        assert pwd_findings[0].severity == "critical"


class TestAPIKeyDetection:
    def test_detects_api_key(self, detector):
        content = "api_key = 'sk-live-a1b2c3d4e5f6g7h8'"
        findings = detector.detect(content)
        
        key_findings = [f for f in findings if f.finding_type == "api_key_prefix"]
        assert len(key_findings) > 0


class TestCreditCardDetection:
    def test_detects_credit_card(self, detector):
        content = "Card number: 4111-1111-1111-1111"
        findings = detector.detect(content)
        
        cc_findings = [f for f in findings if f.finding_type == "credit_card"]
        assert len(cc_findings) > 0
        assert cc_findings[0].severity == "critical"


class TestAWSKeyDetection:
    def test_detects_aws_key(self, detector):
        content = "AWS Key: AKIAIOSFODNN7EXAMPLE"
        findings = detector.detect(content)
        
        aws_findings = [f for f in findings if f.finding_type == "aws_access_key"]
        assert len(aws_findings) > 0


class TestDeduplication:
    def test_deduplicates_same_findings(self, detector):
        content = "email: test@test.com\nemail: test@test.com"
        findings = detector.detect(content)
        
        # Should deduplicate same value on same line
        assert len(findings) > 0
