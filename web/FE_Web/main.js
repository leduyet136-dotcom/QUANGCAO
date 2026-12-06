document.addEventListener('DOMContentLoaded', () => {
  /* =========================================================
     1. MENU MOBILE TOGGLE
     ========================================================= */
  const mobileToggle = document.getElementById('mobileToggle');
  const navMenu = document.getElementById('navMenu');

  if (mobileToggle && navMenu) {
    mobileToggle.addEventListener('click', () => {
      navMenu.classList.toggle('active');
      const icon = mobileToggle.querySelector('i');
      icon.classList.toggle('fa-bars');
      icon.classList.toggle('fa-xmark');
    });

    // Tự đóng menu khi bấm vào link trên mobile
    navMenu.querySelectorAll('a').forEach((link) => {
      link.addEventListener('click', () => {
        navMenu.classList.remove('active');
        const icon = mobileToggle.querySelector('i');
        icon.classList.add('fa-bars');
        icon.classList.remove('fa-xmark');
      });
    });
  }

  /* =========================================================
     2. BỘ LỌC THƯ VIỆN CÔNG TRÌNH THỰC TẾ
     ========================================================= */
  const filterButtons = document.querySelectorAll('.filter-btn');
  const galleryItems = document.querySelectorAll('.gallery-item');

  filterButtons.forEach((btn) => {
    btn.addEventListener('click', () => {
      filterButtons.forEach((b) => b.classList.remove('active'));
      btn.classList.add('active');

      const filterValue = btn.getAttribute('data-filter');

      galleryItems.forEach((item) => {
        const category = item.getAttribute('data-category');
        if (filterValue === 'all' || filterValue === category) {
          item.classList.remove('hidden');
        } else {
          item.classList.add('hidden');
        }
      });
    });
  });

  /* =========================================================
     3. LIGHTBOX PHÓNG TO HÌNH ẢNH MẪU THỰC TẾ
     ========================================================= */
  const lightbox = document.getElementById('lightbox');
  const lightboxImg = document.getElementById('lightboxImg');
  const lightboxTitle = document.getElementById('lightboxTitle');
  const lightboxDesc = document.getElementById('lightboxDesc');
  const lightboxClose = document.getElementById('lightboxClose');

  galleryItems.forEach((item) => {
    item.addEventListener('click', () => {
      const imgSrc = item.querySelector('img').getAttribute('src');
      const title = item.getAttribute('data-title');
      const desc = item.getAttribute('data-desc');

      lightboxImg.setAttribute('src', imgSrc);
      lightboxTitle.textContent = title;
      lightboxDesc.textContent = desc;
      lightbox.classList.add('open');
    });
  });

  if (lightboxClose && lightbox) {
    lightboxClose.addEventListener('click', () => {
      lightbox.classList.remove('open');
    });

    lightbox.addEventListener('click', (e) => {
      if (e.target === lightbox) {
        lightbox.classList.remove('open');
      }
    });
  }

  /* =========================================================
     4. CÔNG CỤ TÍNH DỰ TOÁN CHI PHÍ LÀM BIỂN TẠI XƯỞNG
     ========================================================= */
  const calcWidth = document.getElementById('calcWidth');
  const calcHeight = document.getElementById('calcHeight');
  const calcMaterial = document.getElementById('calcMaterial');
  const totalAreaEl = document.getElementById('totalArea');
  const estimatedPriceEl = document.getElementById('estimatedPrice');

  function formatVND(amount) {
    return new Intl.NumberFormat('vi-VN').format(Math.round(amount)) + ' đ';
  }

  function updateEstimate() {
    if (!calcWidth || !calcHeight || !calcMaterial) return;

    const width = Math.max(0.1, parseFloat(calcWidth.value) || 0);
    const height = Math.max(0.1, parseFloat(calcHeight.value) || 0);
    const unitPrice = parseFloat(calcMaterial.value) || 0;

    const area = width * height;
    const total = area * unitPrice;

    totalAreaEl.textContent = `${area.toFixed(2)} m²`;
    estimatedPriceEl.textContent = formatVND(total);
  }

  if (calcWidth && calcHeight && calcMaterial) {
    calcWidth.addEventListener('input', updateEstimate);
    calcHeight.addEventListener('input', updateEstimate);
    calcMaterial.addEventListener('change', updateEstimate);
    updateEstimate();
  }

  /* =========================================================
     5. FORM ĐĂNG KÝ TƯ VẤN & THÔNG BÁO TOAST
     ========================================================= */
  const quickQuoteForm = document.getElementById('quickQuoteForm');
  const toastMsg = document.getElementById('toastMsg');

  function showToast(message) {
    if (!toastMsg) return;
    toastMsg.textContent = message;
    toastMsg.classList.add('show');
    setTimeout(() => {
      toastMsg.classList.remove('show');
    }, 4500);
  }

  if (quickQuoteForm) {
    quickQuoteForm.addEventListener('submit', (e) => {
      e.preventDefault();

      const name = document.getElementById('custName').value.trim();
      const phone = document.getElementById('custPhone').value.trim();

      if (!name || !phone) {
        showToast('Vui lòng nhập đầy đủ Tên và Số điện thoại!');
        return;
      }

      showToast(
        `Cảm ơn ${name}! Kỹ thuật viên Tân Minh sẽ liên hệ số ${phone} sau ít phút.`
      );
      quickQuoteForm.reset();
    });
  }
}); 