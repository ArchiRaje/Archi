const form = document.querySelector("#agent-form");
const result = document.querySelector("#result");
const errorBox = document.querySelector("#error");

const fields = {
  task: document.querySelector("#task"),
  answer: document.querySelector("#answer"),
  tool: document.querySelector("#tool"),
  expression: document.querySelector("#expression"),
};

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  errorBox.hidden = true;
  result.hidden = true;

  const query = new FormData(form).get("query");
  const response = await fetch("/agent/calculate", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ query }),
  });

  if (!response.ok) {
    const payload = await response.json();
    errorBox.textContent = payload.detail || "The agent could not complete that calculation.";
    errorBox.hidden = false;
    return;
  }

  const payload = await response.json();
  fields.task.textContent = payload.task;
  fields.answer.textContent = payload.answer;
  fields.tool.textContent = payload.tool;
  fields.expression.textContent = payload.expression;
  result.hidden = false;
});
