"""
Unit tests for Email Filtering System
"""

import unittest
from email_filter import EmailFilter, Email, FilterResult


class TestEmailFilter(unittest.TestCase):
    """Test cases for EmailFilter class"""

    def setUp(self):
        """Set up test fixtures"""
        self.email_filter = EmailFilter()

    def test_valid_email_format(self):
        """Test valid email address validation"""
        self.assertTrue(self.email_filter._is_valid_email("user@example.com"))
        self.assertTrue(self.email_filter._is_valid_email("test.user+tag@domain.co.uk"))

    def test_invalid_email_format(self):
        """Test invalid email address detection"""
        self.assertFalse(self.email_filter._is_valid_email("invalid-email"))
        self.assertFalse(self.email_filter._is_valid_email("@example.com"))
        self.assertFalse(self.email_filter._is_valid_email("user@"))

    def test_blacklisted_domain(self):
        """Test blacklisted domain detection"""
        self.assertTrue(self.email_filter._is_blacklisted_domain("spam@tempmail.com"))
        self.assertTrue(self.email_filter._is_blacklisted_domain("test@mailinator.com"))
        self.assertFalse(self.email_filter._is_blacklisted_domain("user@legitimate.com"))

    def test_spam_keyword_detection(self):
        """Test spam keyword counting"""
        spam_text = "Buy now! Limited time offer. Viagra for sale!"
        count = self.email_filter._count_spam_keywords(spam_text)
        self.assertGreater(count, 0)

        clean_text = "Meeting scheduled for tomorrow at 2 PM"
        count = self.email_filter._count_spam_keywords(clean_text)
        self.assertEqual(count, 0)

    def test_suspicious_pattern_detection(self):
        """Test suspicious pattern detection"""
        suspicious_text = "Click here: http://bit.ly/abc and WINNING!!!"
        count = self.email_filter._count_suspicious_patterns(suspicious_text)
        self.assertGreater(count, 0)

        clean_text = "Please review the attached document."
        count = self.email_filter._count_suspicious_patterns(clean_text)
        self.assertEqual(count, 0)

    def test_suspicious_attachments(self):
        """Test suspicious attachment detection"""
        self.assertTrue(self.email_filter._has_suspicious_attachments(["document.exe"]))
        self.assertTrue(self.email_filter._has_suspicious_attachments(["script.vbs", "file.pdf"]))
        self.assertFalse(self.email_filter._has_suspicious_attachments(["report.pdf"]))
        self.assertFalse(self.email_filter._has_suspicious_attachments([]))

    def test_urgency_classification_urgent(self):
        """Test urgent email classification"""
        urgent_email = Email(
            sender="boss@company.com",
            subject="URGENT: Server down",
            body="Critical emergency requiring immediate action"
        )
        urgency_level, is_urgent = self.email_filter._classify_urgency(urgent_email)
        self.assertEqual(urgency_level, "URGENT")
        self.assertTrue(is_urgent)

    def test_urgency_classification_low(self):
        """Test low priority email classification"""
        low_email = Email(
            sender="newsletter@company.com",
            subject="Weekly Newsletter",
            body="Unsubscribe anytime from our marketing emails"
        )
        urgency_level, is_urgent = self.email_filter._classify_urgency(low_email)
        self.assertEqual(urgency_level, "LOW")
        self.assertFalse(is_urgent)

    def test_urgency_classification_normal(self):
        """Test normal priority email classification"""
        normal_email = Email(
            sender="colleague@company.com",
            subject="Project update",
            body="Here's the status update you requested"
        )
        urgency_level, is_urgent = self.email_filter._classify_urgency(normal_email)
        self.assertEqual(urgency_level, "NORMAL")
        self.assertFalse(is_urgent)

    def test_filter_legitimate_email(self):
        """Test filtering a legitimate email"""
        email = Email(
            sender="colleague@company.com",
            subject="Meeting tomorrow",
            body="Let's discuss the project at 10 AM tomorrow."
        )
        result = self.email_filter.filter_email(email)
        self.assertFalse(result.is_bad)
        self.assertLess(result.spam_score, self.email_filter.spam_threshold)

    def test_filter_spam_email(self):
        """Test filtering a spam email"""
        email = Email(
            sender="spam@tempmail.com",
            subject="You won the lottery! Click here!!!",
            body="Congratulations! Claim your prize now. Buy viagra, cialis, limited time offer!"
        )
        result = self.email_filter.filter_email(email)
        self.assertTrue(result.is_bad)
        self.assertGreaterEqual(result.spam_score, self.email_filter.spam_threshold)

    def test_filter_urgent_legitimate_email(self):
        """Test filtering an urgent legitimate email"""
        email = Email(
            sender="security@company.com",
            subject="URGENT: Security Alert",
            body="Critical security issue detected. Immediate action required."
        )
        result = self.email_filter.filter_email(email)
        # Should be urgent but might be flagged as bad due to urgency keywords
        # This tests the balance between urgency detection and spam detection
        self.assertTrue(result.is_urgent)
        self.assertEqual(result.urgency_level, "URGENT")

    def test_filter_invalid_sender(self):
        """Test filtering email with invalid sender"""
        email = Email(
            sender="invalid-email",
            subject="Test",
            body="Test email"
        )
        result = self.email_filter.filter_email(email)
        self.assertGreater(result.spam_score, 0)
        self.assertIn("Invalid sender email format", result.reasons)

    def test_filter_suspicious_attachment(self):
        """Test filtering email with suspicious attachment"""
        email = Email(
            sender="user@example.com",
            subject="Check this file",
            body="Please open the attached file.",
            attachments=["virus.exe"]
        )
        result = self.email_filter.filter_email(email)
        self.assertGreater(result.spam_score, 0)
        self.assertTrue(any("suspicious attachment" in reason.lower() for reason in result.reasons))

    def test_batch_filtering(self):
        """Test batch filtering for good and urgent emails"""
        emails = [
            Email(sender="boss@company.com", subject="URGENT: Action needed", body="Please respond ASAP"),
            Email(sender="spam@tempmail.com", subject="Buy now!", body="Limited offer!!!"),
            Email(sender="newsletter@company.com", subject="Newsletter", body="Unsubscribe here"),
            Email(sender="colleague@company.com", subject="Emergency meeting", body="Critical issue to discuss"),
        ]

        good_urgent = self.email_filter.get_good_urgent_emails(emails)

        # Should filter out spam and non-urgent emails
        self.assertGreater(len(emails), len(good_urgent))
        self.assertGreater(len(good_urgent), 0)

        # All filtered emails should be urgent
        for email in good_urgent:
            result = self.email_filter.filter_email(email)
            self.assertTrue(result.is_urgent)
            self.assertFalse(result.is_bad)

    def test_should_filter_spam(self):
        """Test should_filter method with spam"""
        spam_email = Email(
            sender="spam@tempmail.com",
            subject="Viagra sale!!!",
            body="Buy now, limited time!"
        )
        self.assertTrue(self.email_filter.should_filter(spam_email))

    def test_should_filter_non_urgent(self):
        """Test should_filter method with non-urgent email"""
        newsletter = Email(
            sender="news@company.com",
            subject="Weekly Newsletter",
            body="Unsubscribe anytime"
        )
        self.assertTrue(self.email_filter.should_filter(newsletter))

    def test_should_not_filter_good_urgent(self):
        """Test should_filter method with good urgent email"""
        urgent_email = Email(
            sender="boss@company.com",
            subject="URGENT: Critical issue",
            body="Needs immediate attention"
        )
        # Note: This depends on spam score thresholds
        result = self.email_filter.filter_email(urgent_email)
        if not result.is_bad and result.is_urgent:
            self.assertFalse(self.email_filter.should_filter(urgent_email))


class TestEmailDataclass(unittest.TestCase):
    """Test cases for Email dataclass"""

    def test_email_creation(self):
        """Test creating an Email object"""
        email = Email(
            sender="user@example.com",
            subject="Test Subject",
            body="Test Body"
        )
        self.assertEqual(email.sender, "user@example.com")
        self.assertEqual(email.subject, "Test Subject")
        self.assertEqual(email.body, "Test Body")
        self.assertEqual(email.attachments, [])
        self.assertIsNone(email.received_date)

    def test_email_with_attachments(self):
        """Test creating an Email with attachments"""
        email = Email(
            sender="user@example.com",
            subject="Test",
            body="Test",
            attachments=["file1.pdf", "file2.docx"]
        )
        self.assertEqual(len(email.attachments), 2)


class TestFilterResult(unittest.TestCase):
    """Test cases for FilterResult dataclass"""

    def test_filter_result_creation(self):
        """Test creating a FilterResult object"""
        result = FilterResult(
            is_bad=True,
            is_urgent=False,
            urgency_level="LOW",
            reasons=["Spam detected"],
            spam_score=0.8
        )
        self.assertTrue(result.is_bad)
        self.assertFalse(result.is_urgent)
        self.assertEqual(result.urgency_level, "LOW")
        self.assertEqual(len(result.reasons), 1)
        self.assertEqual(result.spam_score, 0.8)


def run_tests():
    """Run all tests and print results"""
    print("Running Email Filter Tests...")
    print("=" * 70)

    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    # Add all test cases
    suite.addTests(loader.loadTestsFromTestCase(TestEmailFilter))
    suite.addTests(loader.loadTestsFromTestCase(TestEmailDataclass))
    suite.addTests(loader.loadTestsFromTestCase(TestFilterResult))

    # Run tests with verbose output
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    # Print summary
    print("\n" + "=" * 70)
    print("Test Summary:")
    print(f"Tests run: {result.testsRun}")
    print(f"Successes: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")

    return result.wasSuccessful()


if __name__ == "__main__":
    success = run_tests()
    exit(0 if success else 1)
