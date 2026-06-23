document.addEventListener("DOMContentLoaded", function () {

    const cakeTypeEl = document.getElementById("cake_type");
    const flavourEl = document.getElementById("flavour");
    const sizeEl = document.getElementById("cake_size");
    const designEl = document.getElementById("design");
    const customFlavourEl = document.getElementById("custom_flavour");
    const customSizeEl = document.getElementById("custom_size");
    const priceBox = document.getElementById("price_display");

    flavourEl.addEventListener("change", () => {
        customFlavourEl.style.display =
            flavourEl.value === "custom" ? "block" : "none";
        if (flavourEl.value !== "custom") customFlavourEl.value = "";
        calculatePrice();
    });

    sizeEl.addEventListener("change", () => {
        customSizeEl.style.display =
            sizeEl.value === "custom" ? "block" : "none";
        if (sizeEl.value !== "custom") customSizeEl.value = "";
        calculatePrice();
    });

    customSizeEl.addEventListener("input", calculatePrice);
    cakeTypeEl.addEventListener("change", calculatePrice);
    designEl.addEventListener("change", calculatePrice);

    function calculatePrice() {

        const cakeType = cakeTypeEl.value;
        const flavour = flavourEl.value;
        const sizeValue = sizeEl.value === "custom"
            ? parseFloat(customSizeEl.value)
            : parseFloat(sizeEl.value);

        if (!cakeType || !sizeValue) {
            priceBox.innerText = "Total Price: ₹0";
            return;
        }

        const basePrice = {
            Cake: 600,
            Cupcake: 400,
            Pastry: 150
        };

        const flavourPrice = {
            Vanilla: 0,
            Chocolate: 50,
            Butterscotch: 100,
            "Red Velvet": 150,
            custom: 200
        };

        const designPrice = {
            simple: 0,
            semi: 300,
            premium: 700
        };

        let total =
            basePrice[cakeType] * sizeValue +
            (flavourPrice[flavour] || 0) * sizeValue;

        let message = "";

        if (!designEl.value) {
            message = "Design not selected — Baker will design according to occasion, size & flavour.";
        } else if (designEl.value === "ultra") {
            message = "Ultra custom design — price will be shared after design approval.";
        } else {
            total += designPrice[designEl.value];
        }

        priceBox.innerHTML = `
            Total Price: ₹${Math.round(total)}<br>
            <span style="color:#d35400; font-weight:600;">
                ${message}
            </span>
        `;
    }
});

function scrollToSection(sectionId) {
  const element = document.getElementById(sectionId);
  if (element) {
    element.scrollIntoView({ behavior: 'smooth' });
  }
}

function goToCustomize() {
  window.location.href = "{{ url_for('customize.customize') }}";
}

// Navbar scroll handling for all pages
document.addEventListener('DOMContentLoaded', function() {
  const navLinks = document.querySelectorAll('a[href^=\"#\"]');
  navLinks.forEach(link => {
    link.addEventListener('click', function (e) {
      const href = this.getAttribute('href');
      if (href === '#') return;
      const targetId = href.substring(1);
      const targetElement = document.getElementById(targetId);
      if (targetElement) {
        e.preventDefault();
        targetElement.scrollIntoView({ behavior: 'smooth' });
      }
    });
  });
});
