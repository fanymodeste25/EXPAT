"""
Social media monitoring services
"""
import requests
from bs4 import BeautifulSoup
import re
from typing import List, Dict, Optional
import logging
from datetime import datetime
from django.conf import settings

logger = logging.getLogger(__name__)


class SocialWatcherService:
    """
    Service for monitoring social media platforms for job postings
    """

    # Keywords that indicate expatriate/relocation jobs
    EXPAT_KEYWORDS = [
        'expatrié', 'expat', 'expatriate', 'relocation', 'relocate',
        'international relocation', 'visa sponsorship', 'work permit',
        'overseas', 'abroad', 'international opportunity', 'global mobility',
        'immigration support', 'relocation package', 'remote + relocation'
    ]

    def __init__(self, source):
        self.source = source

    def scan(self) -> List[Dict]:
        """
        Scan social source for new job postings
        Returns: List of detected posts
        """
        platform = self.source.platform

        if platform == 'linkedin':
            return self._scan_linkedin()
        elif platform == 'twitter':
            return self._scan_twitter()
        elif platform == 'indeed':
            return self._scan_indeed()
        elif platform == 'custom':
            return self._scan_custom_rss()
        else:
            logger.warning(f"Unsupported platform: {platform}")
            return []

    def _scan_linkedin(self) -> List[Dict]:
        """
        Scan LinkedIn for job postings
        Note: This requires LinkedIn API access or OAuth token
        """
        posts = []

        try:
            # Option 1: Using LinkedIn API (if available)
            if self.source.auth_token:
                posts = self._scan_linkedin_api()
            else:
                # Option 2: Manual monitoring (user uploads posts manually)
                logger.info("LinkedIn API token not available. Posts must be added manually.")

        except Exception as e:
            logger.error(f"Error scanning LinkedIn: {e}")
            self._log_error(str(e))

        return posts

    def _scan_linkedin_api(self) -> List[Dict]:
        """
        Scan LinkedIn using official API or Marketing Developer Platform
        """
        # This is a placeholder - actual implementation depends on LinkedIn API access level
        # LinkedIn APIs: https://docs.microsoft.com/en-us/linkedin/
        posts = []

        try:
            headers = {
                'Authorization': f'Bearer {self.source.auth_token}',
                'Content-Type': 'application/json'
            }

            # Example: Get organization posts (requires appropriate permissions)
            # This would need to be adapted based on actual API access
            url = f'https://api.linkedin.com/v2/shares'  # Placeholder URL

            response = requests.get(url, headers=headers, timeout=30)

            if response.status_code == 200:
                data = response.json()
                # Parse response and extract job postings
                # Implementation depends on actual API structure
                logger.info(f"Successfully fetched LinkedIn data")

            elif response.status_code == 401:
                logger.error("LinkedIn API token expired or invalid")
                self.source.status = 'error'
                self.source.last_error = 'Authentication failed'
                self.source.save()

        except Exception as e:
            logger.error(f"Error calling LinkedIn API: {e}")

        return posts

    def _scan_twitter(self) -> List[Dict]:
        """
        Scan Twitter/X for job postings
        """
        posts = []

        try:
            # Using Twitter API v2 (requires API key)
            if not settings.TWITTER_API_KEY:
                logger.warning("Twitter API key not configured")
                return posts

            import tweepy

            # Setup Twitter API client
            client = tweepy.Client(bearer_token=settings.TWITTER_BEARER_TOKEN)

            # Search for tweets from specific account
            account_id = self.source.account_id
            if account_id:
                # Get recent tweets
                tweets = client.get_users_tweets(
                    id=account_id,
                    max_results=10,
                    tweet_fields=['created_at', 'text', 'author_id']
                )

                if tweets.data:
                    for tweet in tweets.data:
                        # Check if tweet contains expat keywords
                        if self._contains_expat_keywords(tweet.text):
                            posts.append({
                                'platform': 'twitter',
                                'post_id': tweet.id,
                                'post_url': f'https://twitter.com/user/status/{tweet.id}',
                                'post_text': tweet.text,
                                'post_date': tweet.created_at,
                                'media_urls': []
                            })

        except Exception as e:
            logger.error(f"Error scanning Twitter: {e}")
            self._log_error(str(e))

        return posts

    def _scan_indeed(self) -> List[Dict]:
        """
        Scan Indeed for job postings
        Note: Indeed has terms of service restrictions on scraping
        """
        posts = []

        # Indeed provides RSS feeds and API access for partners
        # This is a placeholder for legal integration methods

        logger.info("Indeed integration requires API partnership or RSS feeds")

        return posts

    def _scan_custom_rss(self) -> List[Dict]:
        """
        Scan custom RSS feed
        """
        posts = []

        try:
            import feedparser

            feed = feedparser.parse(self.source.account_url)

            for entry in feed.entries[:10]:
                # Check if entry contains expat keywords
                content = entry.get('summary', '') + ' ' + entry.get('title', '')
                if self._contains_expat_keywords(content):
                    posts.append({
                        'platform': 'custom',
                        'post_id': entry.get('id', entry.get('link')),
                        'post_url': entry.get('link'),
                        'post_text': content,
                        'post_date': datetime(*entry.published_parsed[:6]) if hasattr(entry, 'published_parsed') else datetime.now(),
                        'media_urls': []
                    })

        except Exception as e:
            logger.error(f"Error scanning RSS feed: {e}")
            self._log_error(str(e))

        return posts

    def _contains_expat_keywords(self, text: str) -> bool:
        """
        Check if text contains expatriate/relocation keywords
        """
        text_lower = text.lower()

        # Check configured keywords
        for keyword in self.source.keywords:
            if keyword.lower() in text_lower:
                return True

        # Check default expat keywords
        for keyword in self.EXPAT_KEYWORDS:
            if keyword.lower() in text_lower:
                return True

        return False

    def analyze_post(self, post_text: str) -> Dict:
        """
        Analyze post using NLP to determine if it's a job posting
        and extract relevant information
        """
        from .nlp_analyzer import JobPostAnalyzer

        analyzer = JobPostAnalyzer()
        analysis = analyzer.analyze(post_text)

        return analysis

    def _log_error(self, error_message: str):
        """Log error to WatcherLog"""
        from .models import WatcherLog

        WatcherLog.objects.create(
            source=self.source,
            level='error',
            message=error_message[:200],
            details={'full_error': error_message}
        )

        self.source.error_count += 1
        self.source.last_error = error_message[:500]
        self.source.save()

    def _log_success(self, message: str, details: Dict = None):
        """Log success to WatcherLog"""
        from .models import WatcherLog

        WatcherLog.objects.create(
            source=self.source,
            level='success',
            message=message[:200],
            details=details or {}
        )


class JobPostAnalyzer:
    """
    NLP analyzer for job postings
    Uses simple heuristics and keywords (can be enhanced with ML models)
    """

    JOB_INDICATORS = [
        'hiring', 'looking for', 'seeking', 'recruiting', 'position', 'role',
        'opportunity', 'join our team', 'we are looking', 'apply now',
        'job opening', 'vacancy', 'career opportunity'
    ]

    def analyze(self, text: str) -> Dict:
        """
        Analyze if text is a job posting and extract details
        Returns: {
            'is_job_posting': bool,
            'confidence': float (0-100),
            'extracted_data': dict
        }
        """
        text_lower = text.lower()

        # Check for job indicators
        job_indicators_found = sum(1 for indicator in self.JOB_INDICATORS if indicator in text_lower)

        # Calculate confidence
        confidence = min(100, (job_indicators_found / len(self.JOB_INDICATORS)) * 100 * 5)

        # Extract job details
        extracted_data = {
            'title': self._extract_title(text),
            'location': self._extract_location(text),
            'skills': self._extract_skills(text),
            'salary': self._extract_salary(text),
        }

        return {
            'is_job_posting': confidence > 30,
            'confidence': confidence,
            'extracted_data': extracted_data
        }

    def _extract_title(self, text: str) -> Optional[str]:
        """Extract job title from text"""
        # Simple regex patterns for common job title formats
        patterns = [
            r'hiring\s+(?:a\s+)?([A-Z][a-zA-Z\s]+?)(?:\s+at|\s+for|\s+in)',
            r'looking for\s+(?:a\s+)?([A-Z][a-zA-Z\s]+?)(?:\s+to|\s+for)',
            r'position:\s*([A-Za-z\s]+)',
        ]

        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()

        return None

    def _extract_location(self, text: str) -> Optional[str]:
        """Extract location from text"""
        # Simple pattern matching
        patterns = [
            r'in\s+([A-Z][a-zA-Z\s]+?,\s*[A-Z][a-zA-Z\s]+)',  # City, Country
            r'location:\s*([A-Za-z\s,]+)',
            r'based in\s+([A-Za-z\s,]+)',
        ]

        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1).strip()

        return None

    def _extract_skills(self, text: str) -> List[str]:
        """Extract skills from text"""
        # Common tech/professional skills
        common_skills = [
            'python', 'java', 'javascript', 'react', 'angular', 'vue', 'node',
            'django', 'flask', 'sql', 'postgresql', 'mongodb', 'aws', 'azure',
            'docker', 'kubernetes', 'agile', 'scrum', 'git', 'ci/cd'
        ]

        text_lower = text.lower()
        found_skills = [skill for skill in common_skills if skill in text_lower]

        return found_skills

    def _extract_salary(self, text: str) -> Optional[str]:
        """Extract salary information from text"""
        # Pattern for salary ranges
        patterns = [
            r'(\$[\d,]+ ?- ?\$[\d,]+)',
            r'([\d,]+ ?- ?[\d,]+ ?(?:USD|EUR|GBP))',
            r'salary:?\s*([\d,]+[kK]? ?- ?[\d,]+[kK]?)',
        ]

        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()

        return None
