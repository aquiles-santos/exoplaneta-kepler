const API_BASE_URL = "";

const EXAMPLES = {
  "kepler-227-b": {
    warning: false,
    caption:
      "Na tabela de 09/12/2026 este sinal está como planeta confirmado.",
    values: {
      koi_period: 9.48803557,
      koi_duration: 2.9575,
      koi_depth: 615.8,
      koi_prad: 2.26,
      koi_teq: 793,
      koi_insol: 93.59,
      koi_model_snr: 35.8,
      koi_impact: 0.146,
      koi_steff: 5455,
      koi_slogg: 4.467,
      koi_srad: 0.927,
    },
  },
  k00754: {
    warning: false,
    caption: "Na tabela de 09/12/2026 este sinal está como falso positivo.",
    values: {
      koi_period: 1.736952453,
      koi_duration: 2.40641,
      koi_depth: 8079.2,
      koi_prad: 33.46,
      koi_teq: 1395,
      koi_insol: 891.96,
      koi_model_snr: 505.6,
      koi_impact: 1.276,
      koi_steff: 5805,
      koi_slogg: 4.564,
      koi_srad: 0.791,
    },
  },
  k00753: {
    warning: true,
    caption:
      "Candidato sem rótulo final. A aplicação não conhece a resposta deste sinal.",
    values: {
      koi_period: 19.89913995,
      koi_duration: 1.7822,
      koi_depth: 10829,
      koi_prad: 14.6,
      koi_teq: 638,
      koi_insol: 39.3,
      koi_model_snr: 76.3,
      koi_impact: 0.969,
      koi_steff: 5853,
      koi_slogg: 4.544,
      koi_srad: 0.868,
    },
  },
};

const form = document.querySelector("#prediction-form");
const submitButton = document.querySelector("#submit-prediction");
const formError = document.querySelector("#form-error");
const caption = document.querySelector("#example-caption");
const result = document.querySelector("#result");
const resultClass = document.querySelector("#result-class");
const resultProbability = document.querySelector("#result-probability");
const resultVersion = document.querySelector("#result-version");
const historyEmpty = document.querySelector("#history-empty");
const historyWrap = document.querySelector("#history-wrap");
const historyBody = document.querySelector("#history-body");

let filling = false;
let loadedSnapshot = null;

function fields() {
  return [...form.querySelectorAll("input")].map((input) => ({
    name: input.name,
    label: input.dataset.label,
    unit: input.dataset.unit || "",
    input,
  }));
}

function announce(message) {
  formError.textContent = "";
  window.setTimeout(() => {
    formError.textContent = message;
  }, 30);
}

function clearFieldErrors() {
  for (const field of fields()) {
    field.input.removeAttribute("aria-invalid");
    document.querySelector(`#${field.name}-error`).textContent = "";
  }
}

function problemOf(input) {
  if (input.validity.valueMissing) {
    return "empty";
  }

  if (input.validity.badInput || Number.isNaN(input.valueAsNumber)) {
    return "number";
  }

  if (input.validity.rangeUnderflow || input.validity.rangeOverflow) {
    return "range";
  }

  return null;
}

function messageFor(field, kind) {
  if (kind === "empty") {
    return `${field.label} é obrigatório.`;
  }

  if (kind === "number") {
    return `${field.label} precisa ser um número.`;
  }

  return `${field.label} fora da faixa aceita.`;
}

function validate() {
  clearFieldErrors();
  const invalid = fields().find((field) => problemOf(field.input) !== null);

  if (invalid === undefined) {
    formError.textContent = "";
    return true;
  }

  const message = messageFor(invalid, problemOf(invalid.input));
  document.querySelector(`#${invalid.name}-error`).textContent = message;
  invalid.input.setAttribute("aria-invalid", "true");
  invalid.input.focus();
  announce(message);
  return false;
}

function payloadFromForm() {
  const body = {};

  for (const field of fields()) {
    body[field.name] = field.input.valueAsNumber;
  }

  return body;
}

function clearExampleContext() {
  loadedSnapshot = null;
  caption.hidden = true;
  caption.textContent = "";
  caption.classList.remove("is-warning");

  for (const button of document.querySelectorAll("[data-example]")) {
    button.setAttribute("aria-pressed", "false");
  }
}

function clearResult() {
  result.hidden = true;
  resultClass.textContent = "";
  resultClass.className = "result-class";
  resultProbability.textContent = "";
  resultVersion.textContent = "";
}

function applyValues(values) {
  filling = true;

  for (const field of fields()) {
    const value = values[field.name];
    field.input.value = value === undefined || value === null ? "" : String(value);
  }

  filling = false;
  clearFieldErrors();
  formError.textContent = "";
}

function showCaption(text, warning) {
  caption.hidden = false;
  caption.classList.toggle("is-warning", warning);
  window.setTimeout(() => {
    caption.textContent = text;
  }, 30);
}

function loadExample(key) {
  const example = EXAMPLES[key];
  clearResult();
  clearExampleContext();
  applyValues(example.values);
  loadedSnapshot = {};

  for (const field of fields()) {
    loadedSnapshot[field.name] = field.input.value;
  }

  const button = document.querySelector(`[data-example="${key}"]`);
  button.setAttribute("aria-pressed", "true");
  showCaption(example.caption, example.warning);
}

function onFieldInput(event) {
  const input = event.target;

  if (input instanceof HTMLInputElement && problemOf(input) === null) {
    input.removeAttribute("aria-invalid");
    const slot = document.querySelector(`#${input.name}-error`);

    if (slot !== null) {
      slot.textContent = "";
    }

    if (fields().every((field) => problemOf(field.input) === null)) {
      formError.textContent = "";
    }
  }

  if (filling || loadedSnapshot === null) {
    return;
  }

  const edited = fields().some(
    (field) => field.input.value !== loadedSnapshot[field.name],
  );

  if (!edited) {
    return;
  }

  clearExampleContext();
}

function hasProbabilities(probabilities) {
  if (probabilities === null || probabilities === undefined) {
    return false;
  }

  return (
    typeof probabilities["planeta confirmado"] === "number" &&
    typeof probabilities["falso positivo"] === "number"
  );
}

function formatProbabilities(probabilities) {
  if (!hasProbabilities(probabilities)) {
    return "O modelo não informa a probabilidade desta triagem.";
  }

  const format = new Intl.NumberFormat("pt-BR", {
    style: "percent",
    maximumFractionDigits: 1,
  });
  const confirmed = format.format(probabilities["planeta confirmado"]);
  const falsePositive = format.format(probabilities["falso positivo"]);

  return `${confirmed} planeta confirmado e ${falsePositive} falso positivo.`;
}

function showResult(body) {
  result.hidden = false;
  window.setTimeout(() => {
    resultClass.textContent = `Sugestão: ${body.prediction}`;
    resultClass.classList.add(
      body.prediction === "planeta confirmado"
        ? "is-confirmed"
        : "is-false-positive",
    );
    resultProbability.textContent = formatProbabilities(body.probabilities);
    resultVersion.textContent = `Versão do modelo: ${body.model_version}`;
  }, 30);
}

async function readError(response) {
  try {
    const body = await response.json();

    if (body && body.error && typeof body.error.message === "string") {
      return {
        message: body.error.message,
        field: typeof body.error.field === "string" ? body.error.field : null,
      };
    }
  } catch (error) {
    return {
      message: "Erro interno ao processar a requisição.",
      field: null,
    };
  }

  return {
    message: "Erro interno ao processar a requisição.",
    field: null,
  };
}

function showRequestError(message, fieldName) {
  announce(message);

  if (fieldName === null) {
    return;
  }

  const input = document.querySelector(`#${fieldName}`);
  const slot = document.querySelector(`#${fieldName}-error`);

  if (input === null || slot === null) {
    return;
  }

  slot.textContent = message;
  input.setAttribute("aria-invalid", "true");
  input.focus();
}

function formatInstant(value) {
  const date = new Date(value);

  if (Number.isNaN(date.getTime())) {
    return String(value);
  }

  const formatted = new Intl.DateTimeFormat("pt-BR", {
    dateStyle: "short",
    timeStyle: "short",
    timeZone: "UTC",
  }).format(date);

  return `${formatted} UTC`;
}

function formatMeasure(value) {
  if (typeof value !== "number") {
    return String(value ?? "");
  }

  return new Intl.NumberFormat("pt-BR", {
    maximumFractionDigits: 12,
    useGrouping: false,
  }).format(value);
}

function probabilityCell(probabilities) {
  if (!hasProbabilities(probabilities)) {
    return "não informada";
  }

  return formatProbabilities(probabilities);
}

function measuresList(inputs) {
  const list = document.createElement("ul");
  list.className = "measures";

  for (const field of fields()) {
    const item = document.createElement("li");
    const unit = field.unit === "" ? "" : ` ${field.unit}`;
    item.textContent = `${field.label}: ${formatMeasure(inputs[field.name])}${unit}`;
    list.append(item);
  }

  return list;
}

function historyRow(item) {
  const row = document.createElement("tr");
  const dateCell = document.createElement("td");
  const classCell = document.createElement("td");
  const probability = document.createElement("td");
  const measures = document.createElement("td");
  const details = document.createElement("details");
  const summary = document.createElement("summary");
  const reuse = document.createElement("button");

  dateCell.textContent = formatInstant(item.created_at);
  classCell.textContent = String(item.prediction ?? "");
  probability.textContent = probabilityCell(item.probabilities);
  summary.textContent = "Ver medidas";
  reuse.type = "button";
  reuse.className = "ghost";
  reuse.textContent = "Usar estas medidas";
  reuse.addEventListener("click", () => {
    clearExampleContext();
    clearResult();
    applyValues(item.inputs || {});
    form.scrollIntoView({ block: "start" });
  });
  details.append(summary, measuresList(item.inputs || {}));
  measures.append(details, reuse);
  row.append(dateCell, classCell, probability, measures);
  return row;
}

function renderHistory(items) {
  historyBody.replaceChildren();

  if (items.length === 0) {
    historyWrap.hidden = true;
    historyEmpty.hidden = false;
    historyEmpty.textContent = "Ainda não há predições.";
    return;
  }

  historyEmpty.hidden = true;
  historyWrap.hidden = false;
  historyBody.replaceChildren(...items.map(historyRow));
}

function showHistoryFailure() {
  historyWrap.hidden = true;
  historyEmpty.hidden = false;
  historyEmpty.textContent = "Não foi possível carregar o histórico.";
}

async function loadHistory() {
  const response = await fetch(`${API_BASE_URL}/predictions?limit=20`, {
    headers: { Accept: "application/json" },
  });

  if (!response.ok) {
    throw new Error("history");
  }

  const body = await response.json();
  renderHistory(Array.isArray(body.items) ? body.items : []);
}

async function submitPrediction(event) {
  event.preventDefault();

  if (!validate()) {
    return;
  }

  submitButton.disabled = true;
  submitButton.textContent = "Classificando…";

  try {
    const response = await fetch(`${API_BASE_URL}/predict`, {
      method: "POST",
      headers: {
        Accept: "application/json",
        "Content-Type": "application/json",
      },
      body: JSON.stringify(payloadFromForm()),
    });

    if (!response.ok) {
      const error = await readError(response);
      showRequestError(error.message, error.field);
      return;
    }

    const body = await response.json();
    formError.textContent = "";
    showResult(body);

    try {
      await loadHistory();
    } catch (historyError) {
      showHistoryFailure();
    }
  } catch (error) {
    announce("Não foi possível falar com a API.");
  } finally {
    submitButton.disabled = false;
    submitButton.textContent = "Classificar sinal";
  }
}

for (const button of document.querySelectorAll("[data-example]")) {
  button.setAttribute("aria-pressed", "false");
  button.addEventListener("click", () => {
    loadExample(button.dataset.example);
  });
}

form.addEventListener("input", onFieldInput);
form.addEventListener("submit", (event) => {
  submitPrediction(event);
});
loadHistory().catch(() => {
  showHistoryFailure();
});
