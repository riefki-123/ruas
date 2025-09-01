// ===================================================================
//  main.js untuk Aplikasi Ruang Aspirasi
//  File ini berisi semua JavaScript interaktif untuk sisi mahasiswa
//  dan dashboard admin.
// ===================================================================

/**
 * Fungsi ini akan berjalan setelah seluruh konten halaman (DOM) dimuat.
 * Ini adalah titik masuk utama untuk semua inisialisasi JavaScript.
 */
document.addEventListener('DOMContentLoaded', () => {
    
    // Inisialisasi fungsi yang berjalan di semua halaman
    setupMobileMenu();

    // ===================================================================
    //  Inisialisasi Khusus Per Halaman
    //  Kita cek keberadaan elemen unik di setiap halaman untuk
    //  menjalankan script yang relevan saja.
    // ===================================================================

    // Cek jika kita berada di halaman form pengajuan aspirasi
    const submissionTypeDropdown = document.getElementById('submissionType');
    if (submissionTypeDropdown) {
        setupSubmissionForm(submissionTypeDropdown);
    }

    // Cek jika kita berada di halaman dashboard admin (dengan melihat keberadaan chart)
    const chartContainer = document.getElementById('category-chart');
    if (chartContainer && typeof createCategoryChart === 'function') {
        // Fungsi createCategoryChart akan dipanggil dari inline script
        // di template admin-dashboard.html yang membawa data dari Django.
        console.log('Admin dashboard scripts ready.');
    }

    // Tambahkan animasi saat elemen muncul di layar
    animateElementsOnLoad();
});


// ===================================================================
//  1. Definisi Fungsi
// ===================================================================

/**
 * Mengatur fungsionalitas menu mobile (hamburger menu).
 */
function setupMobileMenu() {
    const menuBtn = document.querySelector('.mobile-menu-btn');
    const navLinks = document.querySelector('.nav-links');
    const userInfo = document.querySelector('.user-info');

    if (menuBtn) {
        menuBtn.addEventListener('click', () => {
            menuBtn.classList.toggle('active');
            if (navLinks) navLinks.classList.toggle('mobile-open');
            if (userInfo) userInfo.classList.toggle('mobile-open');
        });
    }
}

/**
 * Mengatur logika untuk form pengajuan aspirasi.
 * Menampilkan/menyembunyikan field 'Info Kontak' berdasarkan pilihan.
 * @param {HTMLElement} dropdownElement - Elemen <select> untuk jenis pengajuan.
 */
function setupSubmissionForm(dropdownElement) {
    const contactInfoGroup = document.getElementById('contactInfoGroup');
    if (!contactInfoGroup) return;

    // Tampilkan/sembunyikan field saat halaman dimuat, berdasarkan nilai awal
    if (dropdownElement.value === 'Semi-Anonim') {
        contactInfoGroup.style.display = 'block';
    } else {
        contactInfoGroup.style.display = 'none';
    }

    // Tambahkan event listener untuk memantau perubahan
    dropdownElement.addEventListener('change', (event) => {
        if (event.target.value === 'Semi-Anonim') {
            contactInfoGroup.style.display = 'block';
        } else {
            contactInfoGroup.style.display = 'none';
        }
    });
}

/**
 * Membuat bar chart untuk aspirasi per kategori di dashboard admin.
 * Fungsi ini dipanggil dari template HTML dengan membawa data dari Django.
 * @param {object} chartData - Objek berisi { labels: [], data: [] }.
 */
function createCategoryChart(chartData) {
    const chartContainer = document.getElementById('category-chart');
    if (!chartContainer || !chartData) return;

    const maxValue = Math.max(...chartData.data);
    
    // Buat HTML untuk setiap bar dalam chart
    const chartHTML = chartData.labels.map((label, index) => {
        const value = chartData.data[index];
        // Hitung persentase lebar bar berdasarkan nilai tertinggi
        const percentage = maxValue > 0 ? (value / maxValue) * 100 : 0;
        
        return `
          <div class="chart-bar">
            <div class="chart-label">${label}</div>
            <div class="chart-bar-container">
              <div class="chart-bar-fill" style="width: ${percentage}%">
                <span class="chart-value">${value.toLocaleString('id-ID')}</span>
              </div>
            </div>
          </div>
        `;
    }).join('');
    
    chartContainer.innerHTML = chartHTML;
}

/**
 * Menambahkan animasi fade-in sederhana pada elemen-elemen tertentu
 * saat halaman selesai dimuat.
 */
function animateElementsOnLoad() {
    const animatedElements = document.querySelectorAll('.fade-in, .dashboard-widget, .stat-card');
    animatedElements.forEach((element, index) => {
        // Terapkan delay yang berbeda untuk setiap elemen agar muncul berurutan
        element.style.animationDelay = `${index * 100}ms`;
    });
}
