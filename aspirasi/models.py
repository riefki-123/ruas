from django.db import models
# Import BaseUserManager yang akan kita gunakan
from django.contrib.auth.base_user import BaseUserManager
from django.contrib.auth.models import AbstractUser
from django.conf import settings

# ============================================================
# MANAGER: CustomUserManager
# Penjelasan: Class ini akan menangani pembuatan user dan superuser.
# Kita override method `create_user` dan `create_superuser` agar
# tidak lagi menggunakan 'username', melainkan 'email'.
# ============================================================
class CustomUserManager(BaseUserManager):
    """
    Custom user model manager where email is the unique identifiers
    for authentication instead of usernames.
    """
    def create_user(self, email, password, **extra_fields):
        """
        Create and save a User with the given email and password.
        """
        if not email:
            raise ValueError('The Email must be set')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save()
        return user

    def create_superuser(self, email, password, **extra_fields):
        """
        Create and save a SuperUser with the given email and password.
        """
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        
        # Pastikan superuser memiliki flag yang benar
        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')
        
        # Set user_type ke ADMIN untuk superuser
        extra_fields.setdefault('user_type', 'ADMIN')

        return self.create_user(email, password, **extra_fields)


# ============================================================
# MODEL: User
# ============================================================
class User(AbstractUser):
    class UserType(models.TextChoices):
        MAHASISWA = 'MAHASISWA', 'Mahasiswa'
        ADMIN = 'ADMIN', 'Admin'

    username = None
    email = models.EmailField(unique=True, verbose_name='Alamat Email')
    
    npm = models.CharField(max_length=20, unique=True, null=True, blank=True, help_text='Nomor Pokok Mahasiswa')
    phone = models.CharField(max_length=15, null=True, blank=True, verbose_name='Nomor Telepon')
    user_type = models.CharField(max_length=10, choices=UserType.choices, default=UserType.MAHASISWA)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name']
    
    # === BARIS KUNCI YANG DITAMBAHKAN ===
    # Memberitahu Django untuk menggunakan CustomUserManager
    # untuk mengelola object User.
    objects = CustomUserManager()
    # ====================================

    def __str__(self):
        return self.email

# ... (sisa model lainnya: Category, Aspiration, dst. tidak perlu diubah) ...
# (Pastikan sisa file di bawah ini tetap sama seperti sebelumnya)

# ============================================================
# MODEL: Category
# ============================================================
class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = "Categories"

# ============================================================
# MODEL: Aspiration
# ============================================================
class Aspiration(models.Model):
    class SubmissionType(models.TextChoices):
        ANONYMOUS = 'ANONYMOUS', 'Anonymous'
        SEMI_ANONYMOUS = 'SEMI_ANONYMOUS', 'Semi-Anonymous'
        IDENTIFIED = 'IDENTIFIED', 'Identified'

    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        APPROVED = 'APPROVED', 'Approved'
        REJECTED = 'REJECTED', 'Rejected'

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, help_text='NULL untuk aspirasi anonim')
    category = models.ForeignKey(Category, on_delete=models.PROTECT) # PROTECT mirip RESTRICT
    title = models.CharField(max_length=255)
    content = models.TextField()
    submission_type = models.CharField(max_length=20, choices=SubmissionType.choices, default=SubmissionType.ANONYMOUS)
    contact_info = models.CharField(max_length=255, null=True, blank=True, help_text='Untuk aspirasi semi-anonim')
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    is_published = models.BooleanField(default=False)
    rejection_reason = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    moderated_at = models.DateTimeField(null=True, blank=True)
    moderated_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='moderated_aspirations')

    def __str__(self):
        return self.title

# ============================================================
# MODEL: AspirationResponse
# ============================================================
class AspirationResponse(models.Model):
    class ResponseType(models.TextChoices):
        OFFICIAL = 'OFFICIAL_RESPONSE', 'Official Response'
        INTERNAL = 'INTERNAL_NOTE', 'Internal Note'

    aspiration = models.ForeignKey(Aspiration, on_delete=models.CASCADE)
    admin = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    response_content = models.TextField()
    response_type = models.CharField(max_length=20, choices=ResponseType.choices, default=ResponseType.OFFICIAL)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Response for {self.aspiration.title} by {self.admin.email}"

# ============================================================
# MODEL: AspirationVote
# ============================================================
class AspirationVote(models.Model):
    class VoteType(models.TextChoices):
        LIKE = 'LIKE', 'Like'
        DISLIKE = 'DISLIKE', 'Dislike'

    aspiration = models.ForeignKey(Aspiration, on_delete=models.CASCADE)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    vote_type = models.CharField(max_length=10, choices=VoteType.choices, default=VoteType.LIKE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['aspiration', 'user'], name='unique_vote_per_user')
        ]

    def __str__(self):
        return f"{self.user.email} voted {self.vote_type} for {self.aspiration.title}"

# ============================================================
# MODEL: AspirationComment
# ============================================================
class AspirationComment(models.Model):
    aspiration = models.ForeignKey(Aspiration, on_delete=models.CASCADE)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    comment_content = models.TextField()
    is_anonymous = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Comment by {self.user.email} on {self.aspiration.title}"

# ============================================================
# MODEL: ModerationLog
# ============================================================
class ModerationLog(models.Model):
    class Action(models.TextChoices):
        APPROVED = 'APPROVED', 'Approved'
        REJECTED = 'REJECTED', 'Rejected'
        REVIEW = 'UNDER_REVIEW', 'Under Review'

    aspiration = models.ForeignKey(Aspiration, on_delete=models.CASCADE)
    admin = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    action = models.CharField(max_length=20, choices=Action.choices)
    notes = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Log: {self.aspiration.title} - {self.action}"
    
class AdminDashboard(models.Model):
    # Nama field harus SAMA PERSIS dengan nama kolom di VIEW
    total_aspirations = models.IntegerField()
    pending_aspirations = models.IntegerField()
    approved_aspirations = models.IntegerField()
    rejected_aspirations = models.IntegerField()
    sexual_harassment_reports = models.IntegerField()
    
    class Meta:
        managed = False # PENTING: Memberitahu Django untuk tidak mengelola tabel ini
        db_table = 'AdminDashboard' # PENTING: Nama VIEW di database