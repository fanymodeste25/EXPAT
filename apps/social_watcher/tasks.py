"""
Celery tasks for social watcher
"""
from celery import shared_task
import logging
from django.utils import timezone

logger = logging.getLogger(__name__)


@shared_task
def scan_all_recruiter_sources():
    """
    Scan all active social sources for new job postings
    """
    from .models import SocialSource
    from datetime import timedelta

    logger.info("Starting social source scanning...")

    # Get active sources that need to be checked
    now = timezone.now()
    sources = SocialSource.objects.filter(status='active')

    total_posts = 0
    for source in sources:
        try:
            # Check if enough time has passed since last check
            if source.last_checked_at:
                time_since_last_check = (now - source.last_checked_at).total_seconds() / 60
                if time_since_last_check < source.check_frequency:
                    continue

            # Scan source
            result = scan_social_source.delay(source.id)
            logger.info(f"Triggered scan for source {source.id}")

        except Exception as e:
            logger.error(f"Error scheduling scan for source {source.id}: {e}")

    logger.info(f"Social source scanning complete.")


@shared_task
def scan_social_source(source_id: int):
    """
    Scan a specific social source for new posts
    """
    from .models import SocialSource, SocialPost, WatcherLog
    from .services import SocialWatcherService

    try:
        source = SocialSource.objects.get(id=source_id)

        logger.info(f"Scanning source {source_id} ({source.platform} - {source.account_name})")

        # Create service and scan
        service = SocialWatcherService(source)
        posts = service.scan()

        # Update last checked time
        source.last_checked_at = timezone.now()
        source.save()

        new_posts_count = 0

        # Process detected posts
        for post_data in posts:
            try:
                # Check if post already exists
                existing = SocialPost.objects.filter(
                    platform=post_data['platform'],
                    post_id=post_data['post_id']
                ).first()

                if not existing:
                    # Analyze post
                    analysis = service.analyze_post(post_data['post_text'])

                    # Create new post record
                    social_post = SocialPost.objects.create(
                        source=source,
                        platform=post_data['platform'],
                        post_id=post_data['post_id'],
                        post_url=post_data['post_url'],
                        post_text=post_data['post_text'],
                        post_date=post_data['post_date'],
                        media_urls=post_data.get('media_urls', []),
                        is_job_posting=analysis['is_job_posting'],
                        confidence_score=analysis['confidence'],
                        extracted_data=analysis['extracted_data'],
                        status='pending' if analysis['is_job_posting'] else 'irrelevant'
                    )

                    new_posts_count += 1
                    source.total_posts_found += 1

                    # Auto-import if high confidence
                    if analysis['is_job_posting'] and analysis['confidence'] > 80:
                        import_post_as_job.delay(social_post.id)

            except Exception as e:
                logger.error(f"Error processing post: {e}")
                continue

        # Update source stats
        source.save()

        # Log success
        WatcherLog.objects.create(
            source=source,
            level='success',
            message=f"Scan completed. Found {new_posts_count} new posts.",
            details={'new_posts': new_posts_count, 'total_posts': len(posts)}
        )

        logger.info(f"Scan complete for source {source_id}. Found {new_posts_count} new posts.")

        return new_posts_count

    except SocialSource.DoesNotExist:
        logger.error(f"Social source {source_id} not found")
        return 0
    except Exception as e:
        logger.error(f"Error scanning source {source_id}: {e}")
        return 0


@shared_task
def import_post_as_job(post_id: int):
    """
    Import a social post as a job posting
    """
    from .models import SocialPost
    from apps.jobs.models import Job
    from django.utils.text import slugify

    try:
        post = SocialPost.objects.get(id=post_id)

        # Check if already imported
        if post.imported_job:
            logger.warning(f"Post {post_id} already imported as job {post.imported_job.id}")
            return post.imported_job.id

        extracted = post.extracted_data

        # Create job from extracted data
        job = Job.objects.create(
            recruiter=post.source.recruiter,
            title=extracted.get('title', 'Job Opportunity')[:200],
            description=post.post_text,
            requirements=f"Skills: {', '.join(extracted.get('skills', []))}",
            job_type='full_time',  # Default
            country=extracted.get('location', post.source.recruiter.headquarters_country),
            source=post.platform,
            source_url=post.post_url,
            external_id=post.post_id,
            status='draft',  # Recruiter needs to review/publish
            required_skills=extracted.get('skills', []),
            relocation_support=True,  # Assume true for expat jobs
            visa_sponsorship=True,  # Assume true for expat jobs
        )

        # Generate slug
        job.slug = slugify(f"{job.title}-{job.id}")
        job.save()

        # Link post to job
        post.imported_job = job
        post.status = 'imported'
        post.reviewed_at = timezone.now()
        post.save()

        # Update source stats
        post.source.total_jobs_imported += 1
        post.source.save()

        logger.info(f"Imported post {post_id} as job {job.id}")

        return job.id

    except SocialPost.DoesNotExist:
        logger.error(f"Social post {post_id} not found")
        return None
    except Exception as e:
        logger.error(f"Error importing post {post_id} as job: {e}")
        return None


@shared_task
def cleanup_old_posts():
    """
    Clean up old social posts that are irrelevant or processed
    """
    from .models import SocialPost
    from datetime import timedelta

    # Delete irrelevant posts older than 30 days
    cutoff_date = timezone.now() - timedelta(days=30)

    deleted = SocialPost.objects.filter(
        status='irrelevant',
        detected_at__lt=cutoff_date
    ).delete()

    logger.info(f"Cleaned up {deleted[0]} old irrelevant posts")

    return deleted[0]
