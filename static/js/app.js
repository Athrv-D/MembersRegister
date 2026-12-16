const API = "/api";
const loginView = document.getElementById("login-view");
const appView = document.getElementById("app-view");
const loginForm = document.getElementById("login-form");
const loginError = document.getElementById("login-error");
const memberDialog = document.getElementById("member-dialog");
const memberForm = document.getElementById("member-form");
const memberError = document.getElementById("member-error");
const tableBody = document.getElementById("members-table-body");
const searchInput = document.getElementById("search-input");
let searchTimer;
let toastTimer;

async function api(path, options = {}) {
  const response = await fetch(`${API}${path}`, {
    credentials: "same-origin",
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });
  if (response.status === 401) {
    showLogin();
    throw new Error("Your session has expired. Please sign in again.");
  }
  if (response.status === 204) return null;
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.detail || "Something went wrong.");
  return data;
}

function showLogin() {
  appView.classList.add("hidden");
  loginView.classList.remove("hidden");
  loginForm.reset();
}

function showApp() {
  loginView.classList.add("hidden");
  appView.classList.remove("hidden");
  loadDashboard();
  loadMembers();
}

function showToast(message) {
  const toast = document.getElementById("toast");
  toast.textContent = message;
  toast.classList.add("show");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toast.classList.remove("show"), 2600);
}

function escapeHtml(value = "") {
  return String(value).replace(/[&<>"']/g, char => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
  })[char]);
}

function formatDate(value) {
  if (!value) return "—";
  const [year, month, day] = value.split("-");
  return new Date(Number(year), Number(month) - 1, Number(day)).toLocaleDateString("en-IN", {
    day: "2-digit", month: "short", year: "numeric",
  });
}

async function loadDashboard() {
  try {
    const data = await api("/dashboard");
    document.getElementById("total-members").textContent = data.total_members.toLocaleString("en-IN");
    document.getElementById("month-members").textContent = data.added_this_month.toLocaleString("en-IN");
  } catch (error) {
    showToast(error.message);
  }
}

async function loadMembers() {
  const query = searchInput.value.trim();
  tableBody.innerHTML = '<tr><td colspan="5" class="empty-cell">Loading members...</td></tr>';
  try {
    const data = await api(`/members?q=${encodeURIComponent(query)}&limit=500&offset=0`);
    document.getElementById("result-count").textContent = `${data.total} ${data.total === 1 ? "member" : "members"}`;
    document.getElementById("table-summary").textContent = `Showing ${data.items.length} of ${data.total} members`;
    if (!data.items.length) {
      tableBody.innerHTML = `<tr><td colspan="5" class="empty-cell">${query ? "No members match your search." : "No members yet. Add your first member to get started."}</td></tr>`;
      return;
    }
    tableBody.innerHTML = data.items.map(member => {
      const initials = member.name.trim().split(/\s+/).slice(0, 2).map(part => part[0]).join("").toUpperCase();
      return `<tr>
        <td><div class="member-cell"><div class="member-avatar">${escapeHtml(initials)}</div><div><div class="member-name">${escapeHtml(member.name)}</div><div class="member-id">MEM-${String(member.id).padStart(4, "0")}</div></div></div></td>
        <td class="phone-cell">${escapeHtml(member.phone || "—")}</td>
        <td class="date-cell">${formatDate(member.join_date)}</td>
        <td class="address-cell" title="${escapeHtml(member.address || "")}">${escapeHtml(member.address || "—")}</td>
        <td><div class="row-actions"><button class="text-action" data-action="edit" data-id="${member.id}" type="button">Edit</button><button class="text-action delete" data-action="delete" data-id="${member.id}" data-name="${escapeHtml(member.name)}" type="button">Delete</button></div></td>
      </tr>`;
    }).join("");
  } catch (error) {
    tableBody.innerHTML = `<tr><td colspan="5" class="empty-cell">${escapeHtml(error.message)}</td></tr>`;
  }
}

function openAddDialog() {
  memberForm.reset();
  document.getElementById("member-id").value = "";
  document.getElementById("dialog-title").textContent = "Add member";
  document.getElementById("save-member-button").textContent = "Save member";
  document.getElementById("member-join-date").value = new Date().toLocaleDateString("en-CA");
  memberError.textContent = "";
  memberDialog.showModal();
  document.getElementById("member-name").focus();
}

async function openEditDialog(id) {
  try {
    const data = await api(`/members?q=`);
    const member = data.items.find(item => item.id === id);
    if (!member) throw new Error("Member not found. Refresh and try again.");
    document.getElementById("member-id").value = member.id;
    document.getElementById("member-name").value = member.name;
    document.getElementById("member-phone").value = member.phone || "";
    document.getElementById("member-join-date").value = member.join_date;
    document.getElementById("member-address").value = member.address || "";
    document.getElementById("member-notes").value = member.notes || "";
    document.getElementById("dialog-title").textContent = "Edit member";
    document.getElementById("save-member-button").textContent = "Save changes";
    memberError.textContent = "";
    memberDialog.showModal();
  } catch (error) {
    showToast(error.message);
  }
}

loginForm.addEventListener("submit", async event => {
  event.preventDefault();
  loginError.textContent = "";
  const button = loginForm.querySelector("button[type=submit]");
  button.disabled = true;
  button.textContent = "Signing in...";
  try {
    await api("/auth/login", {
      method: "POST",
      body: JSON.stringify({
        username: document.getElementById("login-username").value.trim(),
        password: document.getElementById("login-password").value,
      }),
    });
    showApp();
  } catch (error) {
    loginError.textContent = error.message;
  } finally {
    button.disabled = false;
    button.innerHTML = 'Sign in <span aria-hidden="true">→</span>';
  }
});

document.getElementById("logout-button").addEventListener("click", async () => {
  try { await api("/auth/logout", { method: "POST" }); } catch (_) {}
  showLogin();
});

document.getElementById("add-member-button").addEventListener("click", openAddDialog);
document.getElementById("close-dialog").addEventListener("click", () => memberDialog.close());
document.getElementById("cancel-dialog").addEventListener("click", () => memberDialog.close());
document.getElementById("refresh-button").addEventListener("click", () => {
  loadDashboard();
  loadMembers();
});

searchInput.addEventListener("input", () => {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(loadMembers, 250);
});

document.addEventListener("keydown", event => {
  if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "k" && !appView.classList.contains("hidden")) {
    event.preventDefault();
    searchInput.focus();
  }
});

tableBody.addEventListener("click", async event => {
  const button = event.target.closest("button[data-action]");
  if (!button) return;
  const id = Number(button.dataset.id);
  if (button.dataset.action === "edit") {
    await openEditDialog(id);
    return;
  }
  if (button.dataset.action === "delete") {
    const name = button.dataset.name;
    if (!window.confirm(`Delete ${name} from the member register? This action cannot be undone.`)) return;
    try {
      await api(`/members/${id}`, { method: "DELETE" });
      showToast("Member deleted.");
      loadDashboard();
      loadMembers();
    } catch (error) {
      showToast(error.message);
    }
  }
});

memberForm.addEventListener("submit", async event => {
  event.preventDefault();
  memberError.textContent = "";
  const id = document.getElementById("member-id").value;
  const payload = {
    name: document.getElementById("member-name").value.trim(),
    phone: document.getElementById("member-phone").value.trim() || null,
    join_date: document.getElementById("member-join-date").value,
    address: document.getElementById("member-address").value.trim() || null,
    notes: document.getElementById("member-notes").value.trim() || null,
  };
  const button = document.getElementById("save-member-button");
  button.disabled = true;
  button.textContent = "Saving...";
  try {
    await api(id ? `/members/${id}` : "/members", {
      method: id ? "PUT" : "POST",
      body: JSON.stringify(payload),
    });
    memberDialog.close();
    showToast(id ? "Member updated." : "Member added.");
    loadDashboard();
    loadMembers();
  } catch (error) {
    memberError.textContent = error.message;
  } finally {
    button.disabled = false;
    button.textContent = id ? "Save changes" : "Save member";
  }
});

async function initialise() {
  try {
    await api("/auth/me");
    showApp();
  } catch (_) {
    showLogin();
  }
}

initialise();
