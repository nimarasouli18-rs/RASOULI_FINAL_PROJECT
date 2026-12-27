
const $ = (selector) => document.querySelector(selector);

let allProducts = [];

const numberFa = (value) =>
  new Intl.NumberFormat("fa-IR").format(Number(value || 0));

const moneyFa = (value) =>
  `${numberFa(value)} تومان`;

function safeText(value) {
  return String(value ?? "").replace(/[&<>"']/g, (char) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;",
    '"': "&quot;", "'": "&#039;"
  })[char]);
}

function renderProducts(products) {
  allProducts = products;

  $("#productCount").textContent = numberFa(products.length);
  $("#totalStock").textContent = numberFa(
    products.reduce((sum, p) => sum + Number(p.stock || 0), 0)
  );
  $("#lowStockCount").textContent = numberFa(
    products.filter(p => Number(p.stock) <= 5).length
  );

  const tbody = $("#productsTable");

  if (!products.length) {
    tbody.innerHTML = '<tr><td colspan="6" class="empty-state">هنوز کالایی ثبت نشده است.</td></tr>';
    return;
  }

  tbody.innerHTML = products.map(product => {
    const low = Number(product.stock) <= 5;

    return `
      <tr>
        <td class="product-name">${safeText(product.name)}</td>
        <td>${safeText(product.category || "عمومی")}</td>
        <td>${moneyFa(product.price)}</td>
        <td>${numberFa(product.stock)}</td>
        <td><span class="status ${low ? "status-low" : "status-ok"}">${low ? "موجودی کم" : "موجود"}</span></td>
        <td><button class="delete-product" data-id="${Number(product.id)}" style="border:0;background:#fff0ee;color:#d36b60;border-radius:7px;padding:6px 9px">حذف</button></td>
      </tr>`;
  }).join("");
}

async function loadProducts() {
  try {
    const response = await fetch("/api/products");
    if (!response.ok) throw new Error("خطا در دریافت کالاها");

    const products = await response.json();
    if (!Array.isArray(products)) throw new Error("پاسخ API نامعتبر است");

    renderProducts(products);
  } catch (error) {
    console.error(error);
    $("#productsTable").innerHTML =
      '<tr><td colspan="6" class="empty-state">دریافت اطلاعات ناموفق بود.</td></tr>';
  }
}

$("#productSearch")?.addEventListener("input", (event) => {
  const query = event.target.value.trim().toLowerCase();

  renderProducts(allProducts.filter(product =>
    String(product.name || "").toLowerCase().includes(query)
  ));
});

const modal = $("#productModal");

$("#openProductModal")?.addEventListener("click", () => {
  modal.classList.add("open");
});

$("#closeProductModal")?.addEventListener("click", () => {
  modal.classList.remove("open");
});

modal?.addEventListener("click", (event) => {
  if (event.target === modal) modal.classList.remove("open");
});

$("#productForm")?.addEventListener("submit", async (event) => {
  event.preventDefault();

  const form = event.currentTarget;
  const message = $("#formMessage");
  const button = form.querySelector('button[type="submit"]');
  const data = new FormData(form);

  const product = {
    name: String(data.get("name") || "").trim(),
    category: String(data.get("category") || "").trim(),
    price: Number(data.get("price")),
    stock: Number(data.get("stock"))
  };

  if (!product.name || product.price < 0 || product.stock < 0) {
    message.textContent = "اطلاعات واردشده معتبر نیست.";
    return;
  }

  button.disabled = true;
  button.textContent = "در حال ثبت...";

  try {
    const response = await fetch("/api/products", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify(product)
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({}));
      throw new Error(error.detail || "ثبت کالا انجام نشد.");
    }

    form.reset();
    modal.classList.remove("open");
    await loadProducts();
  } catch (error) {
    message.textContent = error.message;
  } finally {
    button.disabled = false;
    button.textContent = "ثبت کالا";
  }
});

document.addEventListener("click", async (event) => {
  const button = event.target.closest(".delete-product");
  if (!button) return;

  const id = button.dataset.id;

  if (!confirm("آیا از حذف این کالا مطمئن هستید؟")) return;

  try {
    const response = await fetch(`/api/products/${id}`, {
      method: "DELETE"
    });

    if (!response.ok) throw new Error("حذف کالا ناموفق بود.");

    await loadProducts();
  } catch (error) {
    alert(error.message);
  }
});

loadProducts();
