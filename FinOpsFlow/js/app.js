const messageButton = document.querySelector("#messageButton");
const message = document.querySelector("#message");

messageButton.addEventListener("click", () => {
  message.textContent = "Great work! Your sample project is running.";
});
