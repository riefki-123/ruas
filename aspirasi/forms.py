from django.contrib.auth.forms import UserCreationForm
from django import forms
from .models import User, Aspiration, Category, AspirationComment

class CustomUserCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('first_name', 'last_name', 'email', 'npm', 'phone')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Membuat field npm dan phone menjadi required
        self.fields['npm'].required = True
        self.fields['phone'].required = True

# === FORM BARU UNTUK MENGAJUKAN ASPIRASI ===
class AspirationForm(forms.ModelForm):
    class Meta:
        model = Aspiration
        fields = ['title', 'content', 'category', 'submission_type', 'contact_info']
        labels = {
            'title': 'Judul Aspirasi',
            'content': 'Isi Aspirasi',
            'category': 'Kategori',
            'submission_type': 'Jenis Pengajuan',
            'contact_info': 'Info Kontak (Opsional, untuk semi-anonim)',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Filter kategori, jangan tampilkan 'laporan_kekerasan_seksual' di form umum
        self.fields['category'].queryset = Category.objects.exclude(name='laporan_kekerasan_seksual')
        self.fields['contact_info'].help_text = 'Isi jika Anda memilih semi-anonim dan bersedia dihubungi.'

class CommentForm(forms.ModelForm):
    class Meta:
        model = AspirationComment
        fields = ['comment_content']
        widgets = {
            'comment_content': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Tulis komentar Anda di sini...'}),
        }
        labels = {
            'comment_content': '' # Kosongkan label agar tidak muncul
        }

class SensitiveReportForm(forms.ModelForm):
    class Meta:
        model = Aspiration
        # Hanya field judul dan konten yang diisi pengguna
        fields = ['title', 'content']
        labels = {
            'title': 'Judul Laporan',
            'content': 'Detail Kejadian (Jelaskan secara kronologis dan detail)',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['content'].widget = forms.Textarea(attrs={'rows': 10})
        self.fields['content'].help_text = "Informasi Anda akan dijaga kerahasiaannya dan hanya akan diakses oleh tim yang berwenang."