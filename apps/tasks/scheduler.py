from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
import logging

logger = logging.getLogger(__name__)

# Global scheduler instance
scheduler = BackgroundScheduler()


def cleanup_old_chats():
    """Delete chat sessions older than 30 days"""
    from apps.chat.models import ChatSession
    
    cutoff_date = timezone.now() - timedelta(days=30)
    old_sessions = ChatSession.objects.filter(updated_at__lt=cutoff_date)
    count = old_sessions.count()
    
    if count > 0:
        old_sessions.delete()
        logger.info(f"Deleted {count} chat sessions older than 30 days")
    else:
        logger.info("No old chat sessions to delete")


def send_verification_email_task(user_id):
    """Send verification email to user"""
    try:
        user = User.objects.get(id=user_id)
        profile = user.profile
        
        if profile.email_verified:
            logger.info(f"User {user.username} already verified")
            return
        
        # In production, this would send a real email with a verification link
        # For development, we just log it
        verification_url = f"http://localhost:8000/verify/{profile.verification_token}"
        
        subject = "Verify your email address"
        message = f"""
        Hello {user.username},
        
        Thank you for signing up! Please verify your email address by clicking the link below:
        
        {verification_url}
        
        If you didn't sign up for this account, please ignore this email.
        
        Best regards,
        RAG Chatbot Team
        """
        
        send_mail(
            subject,
            message,
            settings.EMAIL_HOST_USER or 'noreply@example.com',
            [user.email],
            fail_silently=False,
        )
        
        logger.info(f"Verification email sent to {user.email}")
        
    except User.DoesNotExist:
        logger.error(f"User with id {user_id} not found")
    except Exception as e:
        logger.error(f"Error sending verification email: {e}")


def queue_verification_email(user_id):
    """Queue a verification email to be sent immediately"""
    scheduler.add_job(
        send_verification_email_task,
        args=[user_id],
        id=f'verify_email_{user_id}',
        replace_existing=True
    )


def start_scheduler():
    """Start the background scheduler with all scheduled jobs"""
    
    # Schedule cleanup job to run daily at 2 AM
    scheduler.add_job(
        cleanup_old_chats,
        trigger=CronTrigger(hour=2, minute=0),
        id='cleanup_old_chats',
        name='Cleanup old chat sessions',
        replace_existing=True
    )
    
    logger.info("Background scheduler started")
    logger.info("Scheduled jobs:")
    logger.info("- Cleanup old chats: Daily at 2:00 AM")
    
    # Start the scheduler if not already running
    if not scheduler.running:
        scheduler.start()


def stop_scheduler():
    """Stop the background scheduler"""
    if scheduler.running:
        scheduler.shutdown()
        logger.info("Background scheduler stopped")
