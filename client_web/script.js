const form = document.getElementById("ask-form");
const input = document.getElementById("question");
const button = document.getElementById("ask-button");
const statusLine = document.getElementById("status");
const answerBox = document.getElementById("answer");

function text(key, fallback) {
  return (window.hbText && window.hbText(key)) || fallback;
}

function showStatus(message, isError) {
  statusLine.textContent = message;
  statusLine.className = isError ? "error" : "";
}

function showAnswer(answer) {
  if (window.marked && window.DOMPurify) {
    answerBox.innerHTML = DOMPurify.sanitize(marked.parse(answer));
  } else {
    answerBox.textContent = answer;
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  const question = input.value.trim();
  if (!question) {
    showStatus(text("status_empty", "Please type a question."), true);
    return;
  }

  button.disabled = true;
  answerBox.innerHTML = "";
  showStatus(text("status_thinking", "Thinking..."), false);

  try {
    const response = await fetch("/api/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question: question }),
    });

    if (!response.ok) {
      showStatus(text("status_rejected", "Your question could not be sent. Please check it and try again."), true);
      return;
    }

    const data = await response.json();
    showStatus("", false);
    showAnswer(data.answer);
  } catch (error) {
    showStatus(text("status_unreachable", "The assistant service is not reachable right now. Please try again later."), true);
  } finally {
    button.disabled = false;
  }
});
