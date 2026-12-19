const form = document.getElementById("ask-form");
const input = document.getElementById("question");
const button = document.getElementById("ask-button");
const statusLine = document.getElementById("status");
const answerBox = document.getElementById("answer");
const chips = document.querySelectorAll(".chip");

// Message in the current page language (ui.js provides hbText).
function text(key, fallback) {
  return (window.hbText && window.hbText(key)) || fallback;
}

function showStatus(message, isError, isLoading) {
  statusLine.textContent = message;
  statusLine.className = isError ? "error" : isLoading ? "loading" : "";
}

function showAnswer(text) {
  if (window.marked && window.DOMPurify) {
    answerBox.innerHTML = DOMPurify.sanitize(marked.parse(text));
  } else {
    answerBox.textContent = text;
  }
}

// While waiting, show what the assistant is doing, so the visitor knows to wait.
const WAIT_STEPS = [
  ["status_step_1", "Searching the catalog..."],
  ["status_step_2", "Checking each branch's stock..."],
  ["status_step_3", "Preparing your answer..."],
];
let waitTimer = null;

function startWaiting() {
  let step = 0;
  const show = () => showStatus(text(WAIT_STEPS[step][0], WAIT_STEPS[step][1]), false, true);
  show();
  waitTimer = setInterval(() => {
    if (step < WAIT_STEPS.length - 1) {
      step += 1;
    }
    show();
  }, 2500);
}

function stopWaiting() {
  clearInterval(waitTimer);
  waitTimer = null;
}

function setBusy(busy) {
  button.disabled = busy;
  chips.forEach((chip) => { chip.disabled = busy; });
}

// Example questions: fill the box and send.
chips.forEach((chip) => {
  chip.addEventListener("click", () => {
    input.value = chip.textContent;
    form.requestSubmit();
  });
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  const question = input.value.trim();
  if (!question) {
    showStatus(text("status_empty", "Please type a question."), true);
    return;
  }

  setBusy(true);
  answerBox.innerHTML = "";
  startWaiting();

  try {
    const response = await fetch("/api/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question: question }),
    });

    if (!response.ok) {
      stopWaiting();
      showStatus(text("status_rejected", "Your question could not be sent. Please check it and try again."), true);
      return;
    }

    const data = await response.json();
    stopWaiting();
    showStatus("", false);
    showAnswer(data.answer);
  } catch (error) {
    stopWaiting();
    showStatus(text("status_unreachable", "The assistant service is not reachable right now. Please try again later."), true);
  } finally {
    stopWaiting();
    setBusy(false);
  }
});
