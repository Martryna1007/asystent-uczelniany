const form = document.querySelector("#ask");
const question = document.querySelector("#question");
const submit = document.querySelector("#submit");
const result = document.querySelector("#result");
const answer = document.querySelector("#answer");
const evidence = document.querySelector("#evidence");
const quote = document.querySelector("#quote");
const citation = document.querySelector("#citation");

document.querySelectorAll(".examples button").forEach((example) => {
  example.addEventListener("click", () => {
    if (submit.disabled) return;
    question.value = example.textContent;
    form.requestSubmit();
  });
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  submit.disabled = true;
  result.hidden = false;
  evidence.hidden = true;
  answer.textContent = "Sprawdzam dokumenty…";
  try {
    const response = await fetch("/api/answer", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({question: question.value})
    });
    const data = await response.json();
    answer.textContent = response.ok ? data.answer : data.error;
    if (data.citation) {
      quote.textContent = data.citation.quote;
      citation.textContent = data.citation.title + " · strona " + data.citation.page + " ↗";
      citation.href = data.citation.pdf;
      evidence.hidden = false;
    }
  } catch {
    answer.textContent = "Nie udało się połączyć z aplikacją. Spróbuj ponownie.";
  } finally {
    submit.disabled = false;
  }
});

