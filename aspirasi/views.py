from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.views import generic
from django.db.models import Count, Q
# Impor LoginRequiredMixin untuk membatasi akses hanya untuk user yang sudah login
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required 
from .forms import CustomUserCreationForm, AspirationForm, CommentForm, SensitiveReportForm
from .models import Aspiration, AspirationVote, AspirationComment, Category
# Impor model Aspiration
from .models import Aspiration

class RegisterView(generic.CreateView):
    form_class = CustomUserCreationForm
    success_url = reverse_lazy('login') 
    template_name = 'registration/register.html'

# === VIEW BARU UNTUK HALAMAN UTAMA ===
class HomeView(LoginRequiredMixin, generic.ListView):
    model = Aspiration
    template_name = 'aspirasi/home.html'
    context_object_name = 'aspirasi_list'

    def get_queryset(self):
        """
        Override method ini untuk memfilter, mengoptimalkan, dan 
        menambahkan anotasi (hitungan) pada data aspirasi.
        """
        return Aspiration.objects.filter(
            status='APPROVED', 
            is_published=True
        ).exclude(
            category__name='laporan_kekerasan_seksual'
        ).annotate(
            # Menghitung jumlah vote dengan tipe 'LIKE'
            total_likes=Count('aspirationvote', filter=Q(aspirationvote__vote_type='LIKE')),
            # Menghitung jumlah vote dengan tipe 'DISLIKE'
            total_dislikes=Count('aspirationvote', filter=Q(aspirationvote__vote_type='DISLIKE')),
            # Menghitung jumlah semua komentar
            total_comments=Count('aspirationcomment')
        ).select_related('category').order_by('-created_at') # Urutkan dari yang terbaru
    
class AspirationCreateView(LoginRequiredMixin, generic.CreateView):
    model = Aspiration
    form_class = AspirationForm
    template_name = 'aspirasi/aspiration_form.html'
    success_url = reverse_lazy('home') # Arahkan ke home setelah berhasil

    def form_valid(self, form):
        """
        Override method ini untuk secara otomatis mengisi field 'user'
        dengan user yang sedang login saat ini sebelum menyimpan.
        """
        form.instance.user = self.request.user
        return super().form_valid(form)
    
class MyAspirationsView(LoginRequiredMixin, generic.ListView):
    model = Aspiration
    template_name = 'aspirasi/my_aspirations.html'
    context_object_name = 'my_aspirations_list'

    def get_queryset(self):
        """
        Override method ini untuk hanya menampilkan aspirasi
        milik user yang sedang login.
        """
        return Aspiration.objects.filter(user=self.request.user).order_by('-created_at')
    
class AspirationDetailView(LoginRequiredMixin, generic.DetailView):
    model = Aspiration
    template_name = 'aspirasi/aspiration_detail.html'
    context_object_name = 'aspirasi'

    def get_context_data(self, **kwargs):
        """
        Memperbarui method ini untuk menambahkan jumlah vote
        dan form komentar ke dalam konteks template.
        """
        context = super().get_context_data(**kwargs)
        
        # Dapatkan objek aspirasi saat ini
        aspirasi = self.get_object()

        # === BAGIAN BARU: HITUNG VOTE DI SINI ===
        context['total_likes'] = aspirasi.aspirationvote_set.filter(vote_type='LIKE').count()
        context['total_dislikes'] = aspirasi.aspirationvote_set.filter(vote_type='DISLIKE').count()
        
        # Pastikan form komentar tetap ada
        context['comment_form'] = CommentForm()
        
        return context

    # ... (method post dan get_queryset tetap sama) ...
    def post(self, request, *args, **kwargs):
        """ Method ini akan menangani request POST (saat form komentar disubmit). """
        self.object = self.get_object() 
        form = CommentForm(request.POST)

        if form.is_valid():
            new_comment = form.save(commit=False)
            new_comment.aspiration = self.object
            new_comment.user = request.user
            new_comment.save()
            return redirect('aspiration-detail', pk=self.object.pk)
        else:
            context = self.get_context_data(object=self.object, comment_form=form)
            return self.render_to_response(context)
            
    def get_queryset(self):
        """
        Pastikan user hanya bisa melihat aspirasi yang sudah dipublikasikan,
        kecuali jika itu adalah aspirasi miliknya sendiri.
        """
        qs = super().get_queryset().filter(status='APPROVED', is_published=True)
        my_aspirations = Aspiration.objects.filter(user=self.request.user)
        return (qs | my_aspirations).distinct()
    
@login_required
@require_POST # Hanya mengizinkan request POST
def vote_aspirasi(request, aspiration_id):
    # Dapatkan objek aspirasi, atau tampilkan 404 jika tidak ditemukan
    aspirasi = get_object_or_404(Aspiration, id=aspiration_id)
    vote_type = request.POST.get('vote_type') # Ambil jenis vote ('LIKE' atau 'DISLIKE')

    # Cek apakah user sudah pernah vote aspirasi ini sebelumnya
    vote, created = AspirationVote.objects.get_or_create(
        user=request.user, 
        aspiration=aspirasi,
        # Defaults digunakan jika objek baru dibuat
        defaults={'vote_type': vote_type} 
    )

    # Jika vote sudah ada (bukan baru dibuat)
    if not created:
        # Jika user menekan tombol yang sama, hapus vote-nya (batal vote)
        if vote.vote_type == vote_type:
            vote.delete()
        # Jika user menekan tombol yang berbeda, ubah jenis vote-nya
        else:
            vote.vote_type = vote_type
            vote.save()
    
    # Arahkan kembali pengguna ke halaman detail aspirasi
    return redirect('aspiration-detail', pk=aspirasi.pk)

class SensitiveReportCreateView(LoginRequiredMixin, generic.CreateView):
    model = Aspiration
    form_class = SensitiveReportForm
    template_name = 'aspirasi/sensitive_report_form.html'
    # Arahkan ke halaman "Aspirasi Saya" setelah berhasil
    success_url = reverse_lazy('my-aspirations') 

    def form_valid(self, form):
        """
        Override method ini untuk mengatur field-field tersembunyi
        secara otomatis.
        """
        # Dapatkan kategori 'laporan_kekerasan_seksual'
        # get_or_create aman digunakan jika kategori belum ada
        sensitive_category, created = Category.objects.get_or_create(
            name='laporan_kekerasan_seksual',
            defaults={'description': 'Laporan kasus kekerasan seksual (rahasia)'}
        )
        
        form.instance.user = self.request.user
        form.instance.category = sensitive_category
        # Paksa tipe pengajuan menjadi 'IDENTIFIED'
        form.instance.submission_type = 'IDENTIFIED'
        # Pastikan statusnya PENDING dan TIDAK dipublikasikan
        form.instance.status = 'PENDING'
        form.instance.is_published = False
        
        self.request.user.save()
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        """ Menambahkan data user ke konteks agar bisa ditampilkan di template. """
        context = super().get_context_data(**kwargs)
        context['user'] = self.request.user
        return context
    
class AdminRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_staff
    
class AdminDashboardView(LoginRequiredMixin, AdminRequiredMixin, generic.TemplateView):
    template_name = 'admin/admin-dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # 1. Mengambil Data Statistik
        total_aspirations = Aspiration.objects.count()
        pending_aspirations = Aspiration.objects.filter(status='PENDING').count()
        
        context['stats'] = {
            'total_aspirations': total_aspirations,
            'pending_aspirations': pending_aspirations,
            'approved_aspirations': Aspiration.objects.filter(status='APPROVED').count(),
            'rejected_aspirations': Aspiration.objects.filter(status='REJECTED').count(),
        }

        # 2. Mengambil Antrian Moderasi (5 terbaru)
        context['moderation_queue'] = Aspiration.objects.filter(status='PENDING').select_related('category').order_by('-created_at')[:5]

        # 3. Mengambil Data untuk Chart Kategori
        category_data = Category.objects.annotate(
            aspiration_count=Count('aspiration')
        ).filter(aspiration_count__gt=0).order_by('-aspiration_count')
        
        context['chart_labels'] = [category.name for category in category_data]
        context['chart_data'] = [category.aspiration_count for category in category_data]

        # 4. Mengambil Aktivitas Terbaru (5 aspirasi terbaru)
        context['recent_activity'] = Aspiration.objects.order_by('-created_at')[:5]
        
        return context