// Small client-side enhancement: prevent accidental double submission.
document.querySelectorAll("form").forEach((form) => {
  form.addEventListener("submit", () => {
    const button = form.querySelector(
      'button[type="submit"], button:not([type])',
    );
    if (button) {
      button.disabled = true;
      button.dataset.originalText = button.textContent;
      button.textContent = "Please wait...";
    }
  });
});
