const WORD_BANK = [
  { norwegian: "katt", english: "cat" },
  { norwegian: "hund", english: "dog" },
  { norwegian: "sol", english: "sun" },
  { norwegian: "måne", english: "moon" },
  { norwegian: "bok", english: "book" },
  { norwegian: "hus", english: "house" },
  { norwegian: "eple", english: "apple" },
  { norwegian: "vann", english: "water" },
  { norwegian: "fugl", english: "bird" },
  { norwegian: "fisk", english: "fish" },
  { norwegian: "sko", english: "shoe" },
  { norwegian: "tre", english: "tree" }
];

const PAIRS_PER_ROUND = 6;

const norwegianColumn = document.getElementById("norwegian-column");
const englishColumn = document.getElementById("english-column");
const scoreDisplay = document.getElementById("score");
const matchesDisplay = document.getElementById("matches");
const totalPairsDisplay = document.getElementById("total-pairs");
const roundDisplay = document.getElementById("round");
const messageDisplay = document.getElementById("message");
const messagePanel = document.querySelector(".message-panel");
const newRoundButton = document.getElementById("new-round");

const state = {
  score: 0,
  matches: 0,
  round: 1,
  currentPairs: [],
  selectedNorwegian: null,
  selectedEnglish: null,
  locked: false
};

function shuffle(items) {
  const copy = [...items];

  for (let index = copy.length - 1; index > 0; index -= 1) {
    const swapIndex = Math.floor(Math.random() * (index + 1));
    [copy[index], copy[swapIndex]] = [copy[swapIndex], copy[index]];
  }

  return copy;
}

function updateStatus(message, tone = "") {
  messageDisplay.textContent = message;
  messagePanel.classList.remove("good", "bad");

  if (tone) {
    messagePanel.classList.add(tone);
  }
}

function updateDashboard() {
  scoreDisplay.textContent = String(state.score);
  matchesDisplay.textContent = String(state.matches);
  totalPairsDisplay.textContent = String(state.currentPairs.length);
  roundDisplay.textContent = String(state.round);
}

function clearSelections() {
  state.selectedNorwegian = null;
  state.selectedEnglish = null;

  document.querySelectorAll(".word-card.selected").forEach((card) => {
    card.classList.remove("selected");
  });
}

function finishRoundIfNeeded() {
  if (state.matches !== state.currentPairs.length) {
    return;
  }

  state.score += 5;
  updateDashboard();
  updateStatus("Amazing! You found every pair. Press New Round to play again.", "good");
}

function markMatch(pairId) {
  document.querySelectorAll(`[data-pair-id="${pairId}"]`).forEach((card) => {
    card.classList.remove("selected");
    card.classList.add("matched");
    card.disabled = true;
  });

  state.matches += 1;
  state.score += 2;
  updateDashboard();
  updateStatus("Great match! Keep going!", "good");
  clearSelections();
  finishRoundIfNeeded();
}

function handleMismatch() {
  state.score = Math.max(0, state.score - 1);
  updateDashboard();
  updateStatus("Not quite. Try another pair.", "bad");

  const firstChoice = state.selectedNorwegian;
  const secondChoice = state.selectedEnglish;
  state.locked = true;

  window.setTimeout(() => {
    firstChoice?.classList.remove("selected");
    secondChoice?.classList.remove("selected");
    clearSelections();
    state.locked = false;
  }, 700);
}

function checkMatch() {
  if (!state.selectedNorwegian || !state.selectedEnglish) {
    return;
  }

  const firstPairId = state.selectedNorwegian.dataset.pairId;
  const secondPairId = state.selectedEnglish.dataset.pairId;

  if (firstPairId === secondPairId) {
    markMatch(firstPairId);
    return;
  }

  handleMismatch();
}

function selectCard(card) {
  if (state.locked || card.classList.contains("matched")) {
    return;
  }

  const isNorwegian = card.dataset.language === "norwegian";
  const previousSelection = isNorwegian ? state.selectedNorwegian : state.selectedEnglish;

  if (previousSelection) {
    previousSelection.classList.remove("selected");
  }

  card.classList.add("selected");

  if (isNorwegian) {
    state.selectedNorwegian = card;
  } else {
    state.selectedEnglish = card;
  }

  updateStatus("Now choose the matching word on the other side.");
  checkMatch();
}

function createCard(text, language, pairId) {
  const button = document.createElement("button");
  button.type = "button";
  button.textContent = text;
  button.className = `word-card ${language}`;
  button.dataset.language = language;
  button.dataset.pairId = pairId;
  button.addEventListener("click", () => selectCard(button));
  return button;
}

function renderBoard() {
  norwegianColumn.innerHTML = "";
  englishColumn.innerHTML = "";

  const norwegianCards = shuffle(state.currentPairs);
  const englishCards = shuffle(state.currentPairs);

  norwegianCards.forEach((pair) => {
    norwegianColumn.appendChild(createCard(pair.norwegian, "norwegian", pair.id));
  });

  englishCards.forEach((pair) => {
    englishColumn.appendChild(createCard(pair.english, "english", pair.id));
  });
}

function startRound(incrementRound = false) {
  if (incrementRound) {
    state.round += 1;
  }

  state.matches = 0;
  state.locked = false;
  clearSelections();

  state.currentPairs = shuffle(WORD_BANK)
    .slice(0, PAIRS_PER_ROUND)
    .map((pair, index) => ({
      ...pair,
      id: `${state.round}-${index}`
    }));

  renderBoard();
  updateDashboard();
  updateStatus("Choose one Norwegian word and one English word.");
}

newRoundButton.addEventListener("click", () => startRound(true));

startRound();
