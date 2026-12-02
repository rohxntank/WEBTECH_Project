(() => {
  document.querySelectorAll("[data-nav] a").forEach((link) => {
    if (new URL(link.href).pathname === window.location.pathname) {
      link.setAttribute("aria-current", "page");
    }
  });
  const toggle = document.querySelector("[data-menu-toggle]");
  const nav = document.querySelector("[data-nav]");
  if (toggle && nav) {
    toggle.addEventListener("click", () => {
      const open = nav.classList.toggle("open");
      toggle.setAttribute("aria-expanded", String(open));
    });
    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && nav.classList.contains("open")) {
        nav.classList.remove("open");
        toggle.setAttribute("aria-expanded", "false");
        toggle.focus();
      }
    });
  }

  // Prevent selecting a test-drive date in the past.
  const dateInput = document.querySelector('input[name="preferred_date"]');
  if (dateInput) {
    const today = new Date();
    const localDate = new Date(today.getTime() - today.getTimezoneOffset() * 60000).toISOString().slice(0, 10);
    dateInput.min = localDate;
  }

  // Friendly client-side phone validation; Django remains the source of truth.
  const enquiryForm = document.querySelector(".enquiry-form");
  if (enquiryForm) {
    enquiryForm.addEventListener("submit", (event) => {
      const phone = enquiryForm.querySelector('input[name="phone"]');
      if (phone && phone.value.replace(/\D/g, "").length < 10) {
        event.preventDefault();
        phone.setCustomValidity("Enter a valid phone number with at least 10 digits.");
        phone.reportValidity();
      }
    });
    const phone = enquiryForm.querySelector('input[name="phone"]');
    if (phone) phone.addEventListener("input", () => phone.setCustomValidity(""));
  }

  // Vehicle finance estimator. The result is illustrative and never submits financial data.
  const emiCar = document.getElementById("emi-car");
  const emiPrice = document.getElementById("emi-price");
  const emiDown = document.getElementById("emi-down");
  const emiRate = document.getElementById("emi-rate");
  const emiYears = document.getElementById("emi-years");
  const emiButton = document.getElementById("emi-calculate");
  const emiResult = document.getElementById("emi-result");
  if (emiCar && emiPrice) {
    emiCar.addEventListener("change", () => {
      if (emiCar.value) emiPrice.value = emiCar.value;
    });
  }
  if (emiButton && emiPrice && emiDown && emiRate && emiYears && emiResult) {
    emiButton.addEventListener("click", () => {
      const price = Number(emiPrice.value);
      const down = Number(emiDown.value);
      const annualRate = Number(emiRate.value);
      const months = Number(emiYears.value) * 12;
      const principal = price - down;
      if (![price, down, annualRate, months].every(Number.isFinite) || !(price > 0) || down < 0 || down >= price || annualRate < 0 || annualRate > 40 || months <= 0) {
        emiResult.innerHTML = "<small>CHECK YOUR INPUTS</small><strong>—</strong><span>Enter a valid price, down payment and interest rate.</span>";
        return;
      }
      const monthlyRate = annualRate / 1200;
      const emi = monthlyRate === 0 ? principal / months :
        principal * monthlyRate * Math.pow(1 + monthlyRate, months) /
        (Math.pow(1 + monthlyRate, months) - 1);
      const formatted = new Intl.NumberFormat("en-IN", {
        maximumFractionDigits: 0
      }).format(emi);
      emiResult.innerHTML = "<small>ESTIMATED MONTHLY EMI</small><strong>₹" + formatted + "</strong><span>Loan amount: ₹" +
        new Intl.NumberFormat("en-IN", {
          maximumFractionDigits: 0
        }).format(principal) +
        " · " + months + " monthly payments</span>";
    });
  }

})();
