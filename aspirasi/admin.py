from django.contrib import admin
from django.utils import timezone
from django.contrib.auth.admin import UserAdmin
from django.utils.html import format_html
from django.core.mail import send_mail
from .models import (
    User, 
    Category, 
    Aspiration, 
    AspirationResponse, 
    AspirationVote, 
    AspirationComment, 
    ModerationLog,
    AdminDashboard
)

# Kustomisasi tampilan untuk Model User di admin
class CustomUserAdmin(UserAdmin):
    model = User
    # Menyesuaikan field yang ditampilkan saat membuat/mengedit user
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Personal info', {'fields': ('first_name', 'last_name', 'npm', 'phone')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
        ('User Type', {'fields': ('user_type',)}),
    )

    list_display = ('email', 'first_name', 'last_name', 'user_type', 'is_staff')
    list_filter = ('user_type', 'is_staff', 'is_superuser', 'is_active', 'groups')
    search_fields = ('email', 'first_name', 'last_name', 'npm')
    ordering = ('email',)

class AspirationResponseInline(admin.TabularInline):
    model = AspirationResponse
    extra = 1 # Jumlah form kosong yang ditampilkan
    fields = ('admin', 'response_content', 'response_type')
    
    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "admin":
            # Otomatis isi field admin dengan user yang sedang login
            kwargs["initial"] = request.user.id
            # Buat field ini read-only agar tidak bisa diubah
            kwargs['queryset'] = User.objects.filter(id=request.user.id)
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

# Kustomisasi tampilan untuk Model Aspiration dengan fitur baru
class AspirationAdmin(admin.ModelAdmin):
    list_display = ('title_with_flag', 'user', 'category', 'status', 'is_published', 'created_at')
    list_filter = ('status', 'is_published', 'category', 'submission_type')
    search_fields = ('title', 'content', 'user__email')
    ordering = ('-created_at',)
    readonly_fields = ('created_at', 'updated_at', 'moderated_at', 'moderated_by')
    
    # Menambahkan fitur inline tanggapan
    inlines = [AspirationResponseInline]

    actions = ['approve_aspirations', 'reject_aspirations']

    @admin.action(description='Setujui dan publikasikan aspirasi terpilih')
    def approve_aspirations(self, request, queryset):
        queryset.update(
            status='APPROVED', 
            is_published=True,
            moderated_by=request.user,
            moderated_at=timezone.now()
        )

        for aspirasi in queryset:
            if aspirasi.user and aspirasi.user.email:
                send_mail(
                    subject=f'Aspirasi Anda "{aspirasi.title}" Telah Disetujui',
                    message=f'Halo {aspirasi.user.first_name},\n\nAspirasi Anda dengan judul "{aspirasi.title}" telah kami setujui dan publikasikan. Terima kasih atas partisipasi Anda.\n\nSalam,\nTim Ruang Aspirasi',
                    from_email='no-reply@kampus.ac.id',
                    recipient_list=[aspirasi.user.email],
                    fail_silently=False,
                )

    @admin.action(description='Tolak aspirasi terpilih')
    def reject_aspirations(self, request, queryset):
        queryset.update(
            status='REJECTED',
            is_published=False,
            moderated_by=request.user,
            moderated_at=timezone.now()
        )

        for aspirasi in queryset:
            if aspirasi.user and aspirasi.user.email:
                send_mail(
                    subject=f'Update Mengenai Aspirasi Anda "{aspirasi.title}"',
                    message=f'Halo {aspirasi.user.first_name},\n\nSetelah melakukan peninjauan, kami memutuskan untuk tidak mempublikasikan aspirasi Anda yang berjudul "{aspirasi.title}".\n\nJika Anda memiliki pertanyaan, silakan hubungi pihak terkait.\n\nSalam,\nTim Ruang Aspirasi',
                    from_email='no-reply@kampus.ac.id',
                    recipient_list=[aspirasi.user.email],
                    fail_silently=False,
                )
    
    @admin.display(description='Judul Aspirasi')
    def title_with_flag(self, obj):
        if obj.category.name == 'laporan_kekerasan_seksual':
            return format_html(
                '<span style="color: red; font-weight: bold;">[RAHASIA]</span> {}',
                obj.title
            )
        return obj.title

@admin.register(AdminDashboard)
class AdminDashboardAdmin(admin.ModelAdmin):
    # Buat agar tidak bisa menambah/menghapus/mengubah data
    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    list_display = (
        'total_aspirations', 
        'pending_aspirations', 
        'approved_aspirations', 
        'rejected_aspirations', 
        'sexual_harassment_reports'
    )

# Mendaftarkan semua model ke panel admin
admin.site.register(User, CustomUserAdmin)
admin.site.register(Category)
admin.site.register(Aspiration, AspirationAdmin) 
admin.site.register(AspirationVote)
admin.site.register(AspirationComment)
admin.site.register(ModerationLog)