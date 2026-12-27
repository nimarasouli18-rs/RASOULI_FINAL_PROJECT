
const $ = (selector) => document.querySelector(selector);

const formatNumber = (value) =>
  new Intl.NumberFormat("fa-IR").format(Number(value || 0));

const formatMoney = (value) =>
  `${new Intl.NumberFormat("fa-IR").format(Number(value || 0))} تومان`;

function escapeHTML(value) {
  return String(value ?? "").replace(/[&<>"']/g, (char) => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#039;"
  })[char]);
}

function animateNumber(element, target, money = false) {
  if (!element) return;

  const end = Number(target || 0);
  const duration = 850;
  const startTime = performance.now();

  function frame(now) {
    const progress = Math.min((now - startTime) / duration, 1);
    const eased = 1 - Math.pow(1 - progress, 3);
    const value = Math.round(end * eased);

    element.textContent = money
      ? formatMoney(value)
      : formatNumber(value);

    if (progress < 1) requestAnimationFrame(frame);
  }

  requestAnimationFrame(frame);
}

function renderProducts(products) {
  const table = $("#productsTable");
  const alerts = $("#lowStockList");

  const lowStock = products.filter(
    (product) => Number(product.stock) <= 5
  );

  const totalStock = products.reduce(
    (sum, product) => sum + Number(product.stock || 0), 0
  );

  const inventoryValue = products.reduce(
    (sum, product) =>
      sum + Number(product.price || 0) * Number(product.stock || 0), 0
  );

  animateNumber($("#productCount"), products.length);
  animateNumber($("#totalStock"), totalStock);
  animateNumber($("#inventoryValue"), inventoryValue, true);
  animateNumber($("#lowStockCount"), lowStock.length);

  $("#alertCount").textContent = formatNumber(lowStock.length);

  const recentProducts = [...products].reverse().slice(0, 6);

  if (!recentProducts.length) {
    table.innerHTML = `
      <tr><td colspan="5" class="empty-state">
        هنوز کالایی ثبت نشده است.
      </td></tr>`;
  } else {
    table.innerHTML = recentProducts.map((product) => {
      const stock = Number(product.stock || 0);
      const status = stock <= 5
        ? '<span class="status status-low">موجودی کم</span>'
        : '<span class="status status-ok">موجود</span>';

      return `
        <tr>
          <td class="product-name">${escapeHTML(product.name)}</td>
          <td>${escapeHTML(product.category || "عمومی")}</td>
          <td>${formatMoney(product.price)}</td>
          <td>${formatNumber(stock)}</td>
          <td>${status}</td>
        </tr>`;
    }).join("");
  }

  if (!lowStock.length) {
    alerts.innerHTML = `
      <div class="empty-state">
        <div style="font-size:23px;margin-bottom:8px;color:#22aa91">✓</div>
        در حال حاضر کالایی با موجودی پایین وجود ندارد.
      </div>`;
  } else {
    alerts.innerHTML = lowStock.slice(0, 6).map((product) => `
      <div class="alert-item">
        <span class="alert-symbol">!</span>
        <span>
          <b>${escapeHTML(product.name)}</b>
          <small>${escapeHTML(product.category || "بدون دسته‌بندی")}</small>
        </span>
        <span class="alert-stock">${formatNumber(product.stock)} عدد</span>
      </div>
    `).join("");
  }
}

async function loadProducts() {
  const table = $("#productsTable");

  try {
    const response = await fetch("/api/products");

    if (!response.ok) {
      throw new Error("خطا در دریافت اطلاعات محصولات");
    }

    const products = await response.json();

    if (!Array.isArray(products)) {
      throw new Error("ساختار پاسخ API معتبر نیست");
    }

    renderProducts(products);
  } catch (error) {
    console.error("StoreFlow:", error);

    table.innerHTML = `
      <tr><td colspan="5" class="empty-state">
        دریافت اطلاعات محصولات ناموفق بود. اتصال API را بررسی کنید.
      </td></tr>`;

    $("#lowStockList").innerHTML = `
      <div class="empty-state">امکان دریافت اطلاعات موجودی وجود ندارد.</div>`;
  }
}

// تاریخ امروز
const today = new Date();
$("#today").textContent = today.toLocaleDateString("fa-IR", {
  weekday: "long",
  day: "numeric",
  month: "long"
});

// منوی موبایل
$("#menuToggle")?.addEventListener("click", () => {
  $("#sidebar").classList.toggle("open");
});

document.addEventListener("click", (event) => {
  const sidebar = $("#sidebar");
  const toggle = $("#menuToggle");

  if (
    window.innerWidth <= 850 &&
    sidebar.classList.contains("open") &&
    !sidebar.contains(event.target) &&
    !toggle.contains(event.target)
  ) {
    sidebar.classList.remove("open");
  }
});

// پنجره افزودن محصول
const modal = $("#productModal");

$("#openProductModal")?.addEventListener("click", () => {
  modal.classList.add("open");
});

$("#closeProductModal")?.addEventListener("click", () => {
  modal.classList.remove("open");
});

modal?.addEventListener("click", (event) => {
  if (event.target === modal) {
    modal.classList.remove("open");
  }
});

// ثبت محصول با API فعلی
$("#productForm")?.addEventListener("submit", async (event) => {
  event.preventDefault();

  const form = event.currentTarget;
  const message = $("#formMessage");
  const submitButton = form.querySelector('button[type="submit"]');
  const formData = new FormData(form);

  const product = {
    name: String(formData.get("name") || "").trim(),
    category: String(formData.get("category") || "").trim(),
    price: Number(formData.get("price")),
    stock: Number(formData.get("stock"))
  };

  if (!product.name || product.price < 0 || product.stock < 0) {
    message.textContent = "لطفاً اطلاعات معتبر وارد کنید.";
    return;
  }

  submitButton.disabled = true;
  submitButton.textContent = "در حال ثبت...";
  message.textContent = "";

  try {
    const response = await fetch("/api/products", {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify(product)
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({}));
      throw new Error(error.detail || "ثبت کالا ناموفق بود.");
    }

    form.reset();
    modal.classList.remove("open");
    await loadProducts();
  } catch (error) {
    message.textContent = error.message;
  } finally {
    submitButton.disabled = false;
    submitButton.textContent = "ثبت کالا";
  }
});

// بارگذاری اولیه
loadProducts();
