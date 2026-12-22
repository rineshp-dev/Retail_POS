const navButtons = document.querySelectorAll(".nav-item");
const crumb = document.getElementById("crumb");
const pageContent = document.getElementById("pageContent");
const sidebar = document.getElementById("sidebar");

function showSection(section) {
  navButtons.forEach((button) => {
    const active = button.dataset.view === section;
    button.classList.toggle("active", active);
  });
  const activeButton = [...navButtons].find((button) => button.dataset.view === section);
  const title = activeButton ? activeButton.textContent.trim().replace(/F2$/, "").trim() : "Overview";
  crumb.textContent = title;
  if (section === "overview") {
    window.location.hash = "";
    return;
  }
  // The navigation shell is in place; feature pages are added incrementally.
  const labels = {
    pos: ["Point of sale", "Checkout workspace"],
    sales: ["Sales", "Review transactions, refunds and receipts."],
    products: ["Products", "Manage your product catalogue, SKUs and prices."],
    inventory: ["Inventory", "Monitor stock levels, movements and reorder alerts."],
    staff: ["Staff", "Manage employee accounts, roles and access."],
    customers: ["Customers", "Manage customer profiles and purchase history."],
    suppliers: ["Suppliers", "Maintain supplier records and purchasing."],
    reports: ["Reports", "Explore sales, profit and operational reports."],
    settings: ["Settings", "Configure your store and POS preferences."]
  };
  const [heading, description] = labels[section] || ["Workspace", "Your retail workspace."];
  pageContent.innerHTML = `<div class="welcome-row"><div><p class="eyebrow">RETAIL WORKSPACE</p><h1>${heading}</h1><p class="subheading">${description}</p></div><button class="primary-button" onclick="showSection('overview')">← Back to overview</button></div><section class="panel"><h2>${heading} workspace</h2><p class="subheading">This module is scaffolded for the next development phase. The database foundation and navigation are ready.</p></section><footer>© 2026 RetailFlow <span>Built for better retail.</span></footer>`;
  window.location.hash = section;
}
navButtons.forEach((button) => button.addEventListener("click", () => showSection(button.dataset.view)));
document.querySelectorAll("[data-go]").forEach((button) => button.addEventListener("click", () => showSection(button.dataset.go)));
document.getElementById("mobileMenu").addEventListener("click", () => sidebar.classList.toggle("open"));
document.addEventListener("keydown", (event) => {
  if (event.key === "F2") {
    event.preventDefault();
    showSection("pos");
  }
});
