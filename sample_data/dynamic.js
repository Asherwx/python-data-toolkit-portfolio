const batches = [
  [
    { title: "Sample A", value: "10" },
    { title: "Sample B", value: "20" },
  ],
  [{ title: "Sample C", value: "30" }],
];

let batchIndex = 0;
const container = document.querySelector("#items");
const button = document.querySelector("#load-more");

function renderNextBatch() {
  for (const item of batches[batchIndex] || []) {
    const card = document.createElement("article");
    card.className = "item";
    card.innerHTML = `<h2 class="title">${item.title}</h2><span class="value">${item.value}</span>`;
    container.appendChild(card);
  }
  batchIndex += 1;
  if (batchIndex >= batches.length) button.hidden = true;
}

button.addEventListener("click", renderNextBatch);
setTimeout(renderNextBatch, 80);

