const form = document.getElementById("ask-form");
const input = document.getElementById("question");
const button = document.getElementById("ask-button");
const statusLine = document.getElementById("status");
const answerBox = document.getElementById("answer");

function showStatus(message, isError) {
  statusLine.textContent = message;
  statusLine.className = isError ? "error" : "";
}

function showAnswer(text) {
  if (window.marked && window.DOMPurify) {
    answerBox.innerHTML = DOMPurify.sanitize(marked.parse(text));
  } else {
    answerBox.textContent = text;
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  const question = input.value.trim();
  if (!question) {
    showStatus("Please type a question.", true);
    return;
  }

  button.disabled = true;
  answerBox.innerHTML = "";
  showStatus("Thinking...", false);

  try {
    const response = await fetch("/api/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question: question }),
    });

    if (!response.ok) {
      showStatus("Your question could not be sent. Please check it and try again.", true);
      return;
    }

    const data = await response.json();
    showStatus("", false);
    showAnswer(data.answer);
  } catch (error) {
    showStatus("The assistant service is not reachable right now. Please try again later.", true);
  } finally {
    button.disabled = false;
  }
});