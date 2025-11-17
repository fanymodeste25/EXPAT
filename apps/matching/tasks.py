"""
Celery tasks for matching
"""
from celery import shared_task
import logging

logger = logging.getLogger(__name__)


@shared_task
def run_daily_matching():
    """
    Run daily matching for all active candidates
    """
    from apps.candidates.models import Candidate
    from .services import MatchingService

    logger.info("Starting daily matching process...")

    matching_service = MatchingService()
    candidates = Candidate.objects.filter(
        is_actively_looking=True,
        is_visible_to_recruiters=True
    )

    total_matches = 0
    for candidate in candidates:
        try:
            matches = matching_service.find_matches_for_candidate(candidate, min_score=70, limit=10)
            total_matches += len(matches)
            logger.info(f"Found {len(matches)} matches for candidate {candidate.id}")
        except Exception as e:
            logger.error(f"Error matching candidate {candidate.id}: {e}")

    logger.info(f"Daily matching complete. Total matches created: {total_matches}")
    return total_matches


@shared_task
def match_candidate_to_jobs(candidate_id: int):
    """
    Find job matches for a specific candidate
    """
    from apps.candidates.models import Candidate
    from .services import MatchingService

    try:
        candidate = Candidate.objects.get(id=candidate_id)
        matching_service = MatchingService()
        matches = matching_service.find_matches_for_candidate(candidate, min_score=60, limit=20)

        logger.info(f"Found {len(matches)} matches for candidate {candidate_id}")
        return len(matches)

    except Candidate.DoesNotExist:
        logger.error(f"Candidate {candidate_id} not found")
        return 0
    except Exception as e:
        logger.error(f"Error matching candidate {candidate_id}: {e}")
        return 0


@shared_task
def match_job_to_candidates(job_id: int):
    """
    Find candidate matches for a specific job
    """
    from apps.jobs.models import Job
    from .services import MatchingService

    try:
        job = Job.objects.get(id=job_id)
        matching_service = MatchingService()
        matches = matching_service.find_matches_for_job(job, min_score=60, limit=20)

        logger.info(f"Found {len(matches)} matches for job {job_id}")
        return len(matches)

    except Job.DoesNotExist:
        logger.error(f"Job {job_id} not found")
        return 0
    except Exception as e:
        logger.error(f"Error matching job {job_id}: {e}")
        return 0


@shared_task
def send_job_recommendations():
    """
    Send job recommendations to candidates via email
    """
    from apps.candidates.models import Candidate
    from .models import JobMatch
    from apps.messaging.models import Notification
    from django.utils import timezone
    from datetime import timedelta

    logger.info("Sending job recommendations...")

    # Get candidates who want daily notifications
    candidates = Candidate.objects.filter(
        is_actively_looking=True,
        preferences__email_notifications=True,
        preferences__notification_frequency='daily'
    )

    total_sent = 0
    for candidate in candidates:
        try:
            # Get new matches from last 24 hours
            yesterday = timezone.now() - timedelta(days=1)
            new_matches = JobMatch.objects.filter(
                candidate=candidate,
                status='pending',
                matched_at__gte=yesterday,
                notification_sent=False
            ).order_by('-overall_score')[:5]

            if new_matches:
                # Create notification
                match_count = new_matches.count()
                Notification.objects.create(
                    user=candidate.user,
                    notification_type='new_job_match',
                    title=f"You have {match_count} new job match(es)!",
                    message=f"Check out {match_count} new job opportunities that match your profile.",
                    action_url='/candidate/matches'
                )

                # Mark as notified
                new_matches.update(notification_sent=True, notification_sent_at=timezone.now())
                total_sent += 1

                logger.info(f"Sent {match_count} job recommendations to candidate {candidate.id}")

        except Exception as e:
            logger.error(f"Error sending recommendations to candidate {candidate.id}: {e}")

    logger.info(f"Job recommendations sent to {total_sent} candidates")
    return total_sent
