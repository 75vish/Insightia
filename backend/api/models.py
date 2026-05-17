from django.db import models
from django.contrib.auth.models import User
from django.conf import settings

class Interest(models.Model):
    name = models.CharField(max_length=200, unique=True)

    def __str__(self):
        return self.name


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    interests = models.ManyToManyField(Interest, blank=True)
    is_subscribed = models.BooleanField(default=False)

    def __str__(self):
        return self.user.username

class Content(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField()
    interests = models.ManyToManyField(Interest)
    created_at = models.DateTimeField(auto_now_add=True)
    authors = models.CharField(max_length=500, blank=True, null=True)
    source = models.CharField(max_length=50, default='admin')  # 'arxiv' or 'admin'
    arxiv_id = models.CharField(max_length=50, blank=True, null=True)
    topic = models.CharField(max_length=200, blank=True, null=True) # New field for topic
    url = models.URLField(max_length=500, blank=True, null=True)

    def __str__(self):
        return self.title


class SavedContent(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.ForeignKey(Content, on_delete=models.CASCADE)
    saved_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "content")

    def __str__(self):
        return f"{self.user.username} saved {self.content.title}"

class LikedContent(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    content = models.ForeignKey('Content', on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'content')  # Prevent duplicate likes

    def __str__(self):
        return f"{self.user.username} liked {self.content.title}"
    
from django.db.models.signals import post_save
from django.dispatch import receiver

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.get_or_create(user=instance)