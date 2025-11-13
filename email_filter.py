"""
Email Filtering System
Filters bad emails and classifies email urgency
"""

import re
from dataclasses import dataclass
from typing import List, Optional
from datetime import datetime
from email_validator import validate_email, EmailNotValidError


@dataclass
class Email:
    """Represents an email message"""
    sender: str
    subject: str
    body: str
    received_date: Optional[str] = None
    attachments: Optional[List[str]] = None

    def __post_init__(self):
        if self.attachments is None:
            self.attachments = []


@dataclass
class FilterResult:
    """Result of email filtering"""
    is_bad: bool
    is_urgent: bool
    urgency_level: str  # URGENT, NORMAL, LOW
    reasons: List[str]
    spam_score: float


class EmailFilter:
    """Email filtering system for detecting bad emails and classifying urgency"""

    # Spam and bad email indicators
    SPAM_KEYWORDS = [
        'viagra', 'cialis', 'lottery', 'winner', 'congratulations',
        'claim your prize', 'act now', 'limited time', 'click here',
        'buy now', 'order now', 'discount', '100% free', 'no cost',
        'mlm', 'multi-level marketing', 'make money fast', 'work from home',
        'nigerian prince', 'inheritance', 'bitcoin giveaway'
    ]

    # Urgency indicators
    URGENT_KEYWORDS = [
        'urgent', 'asap', 'immediately', 'emergency', 'critical',
        'action required', 'time sensitive', 'deadline', 'expiring',
        'important notice', 'security alert', 'account suspended',
        'verify your account', 'confirm immediately', 'respond now'
    ]

    # Low priority indicators
    LOW_PRIORITY_KEYWORDS = [
        'newsletter', 'unsubscribe', 'promotion', 'sale', 'offer',
        'marketing', 'advertisement', 'subscription', 'digest',
        'weekly update', 'monthly report', 'notification'
    ]

    # Blacklisted domains (common spam sources)
    BLACKLISTED_DOMAINS = [
        'tempmail.com', 'throwaway.email', '10minutemail.com',
        'guerrillamail.com', 'mailinator.com', 'spam4.me'
    ]

    # Suspicious patterns
    SUSPICIOUS_PATTERNS = [
        r'https?://bit\.ly/',  # Shortened URLs
        r'https?://tinyurl\.com/',
        r'\b(?:click|tap)\s+here\b',
        r'\$\$\$',  # Multiple dollar signs
        r'!!!+',  # Multiple exclamation marks
        r'[A-Z]{10,}',  # Excessive caps
        r'(?:re:?\s*){3,}',  # Multiple RE: prefixes
    ]

    def __init__(self):
        """Initialize the email filter"""
        self.spam_threshold = 0.5  # Score above this is considered spam

    def filter_email(self, email: Email) -> FilterResult:
        """
        Filter an email and determine if it's bad and its urgency level

        Args:
            email: Email object to filter

        Returns:
            FilterResult with filtering decision and details
        """
        reasons = []
        spam_score = 0.0

        # Check if email is valid
        if not self._is_valid_email(email.sender):
            reasons.append("Invalid sender email format")
            spam_score += 0.5

        # Check for blacklisted domain
        if self._is_blacklisted_domain(email.sender):
            reasons.append("Sender from blacklisted domain")
            spam_score += 0.7

        # Check for spam keywords
        spam_keyword_count = self._count_spam_keywords(email.subject + " " + email.body)
        if spam_keyword_count > 0:
            reasons.append(f"Contains {spam_keyword_count} spam keyword(s)")
            spam_score += min(spam_keyword_count * 0.2, 0.6)

        # Check for suspicious patterns
        suspicious_count = self._count_suspicious_patterns(email.subject + " " + email.body)
        if suspicious_count > 0:
            reasons.append(f"Contains {suspicious_count} suspicious pattern(s)")
            spam_score += min(suspicious_count * 0.15, 0.4)

        # Check for suspicious attachments
        if self._has_suspicious_attachments(email.attachments):
            reasons.append("Contains suspicious attachment types")
            spam_score += 0.3

        # Determine if email is bad
        is_bad = spam_score >= self.spam_threshold

        # Classify urgency
        urgency_level, is_urgent = self._classify_urgency(email)

        if is_bad:
            reasons.append(f"Spam score: {spam_score:.2f} (threshold: {self.spam_threshold})")

        return FilterResult(
            is_bad=is_bad,
            is_urgent=is_urgent,
            urgency_level=urgency_level,
            reasons=reasons if reasons else ["Email appears legitimate"],
            spam_score=spam_score
        )

    def _is_valid_email(self, email_address: str) -> bool:
        """Validate email address format"""
        try:
            validate_email(email_address, check_deliverability=False)
            return True
        except EmailNotValidError:
            return False

    def _is_blacklisted_domain(self, email_address: str) -> bool:
        """Check if email domain is blacklisted"""
        try:
            domain = email_address.split('@')[1].lower()
            return any(blacklisted in domain for blacklisted in self.BLACKLISTED_DOMAINS)
        except IndexError:
            return False

    def _count_spam_keywords(self, text: str) -> int:
        """Count spam keywords in text"""
        text_lower = text.lower()
        return sum(1 for keyword in self.SPAM_KEYWORDS if keyword in text_lower)

    def _count_suspicious_patterns(self, text: str) -> int:
        """Count suspicious patterns in text"""
        count = 0
        for pattern in self.SUSPICIOUS_PATTERNS:
            if re.search(pattern, text, re.IGNORECASE):
                count += 1
        return count

    def _has_suspicious_attachments(self, attachments: Optional[List[str]]) -> bool:
        """Check for suspicious attachment types"""
        if not attachments:
            return False

        suspicious_extensions = ['.exe', '.bat', '.cmd', '.scr', '.vbs', '.js', '.jar']
        return any(
            any(attachment.lower().endswith(ext) for ext in suspicious_extensions)
            for attachment in attachments
        )

    def _classify_urgency(self, email: Email) -> tuple[str, bool]:
        """
        Classify email urgency level

        Returns:
            Tuple of (urgency_level, is_urgent)
        """
        combined_text = (email.subject + " " + email.body).lower()

        # Check for urgent keywords
        urgent_count = sum(1 for keyword in self.URGENT_KEYWORDS if keyword in combined_text)

        # Check for low priority indicators
        low_priority_count = sum(1 for keyword in self.LOW_PRIORITY_KEYWORDS if keyword in combined_text)

        # Determine urgency level
        if urgent_count >= 2 or any(keyword in email.subject.lower() for keyword in ['urgent', 'emergency', 'critical']):
            return ("URGENT", True)
        elif low_priority_count >= 1:
            return ("LOW", False)
        else:
            return ("NORMAL", False)

    def should_filter(self, email: Email) -> bool:
        """
        Determine if email should be filtered out (bad or not urgent)

        Args:
            email: Email to check

        Returns:
            True if email should be filtered out, False otherwise
        """
        result = self.filter_email(email)
        return result.is_bad or not result.is_urgent

    def get_good_urgent_emails(self, emails: List[Email]) -> List[Email]:
        """
        Filter a list of emails to return only good and urgent emails

        Args:
            emails: List of Email objects

        Returns:
            List of emails that are not bad and are urgent
        """
        filtered = []
        for email in emails:
            result = self.filter_email(email)
            if not result.is_bad and result.is_urgent:
                filtered.append(email)
        return filtered
