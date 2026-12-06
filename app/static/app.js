document.getElementById("year").textContent = new Date().getFullYear();

const content = document.getElementById("content");
const counter = document.getElementById("char-count");
if (content && counter) {
  const updateCount = () => {
    const count = content.value.length;
    counter.textContent = `${count} character${count === 1 ? "" : "s"}`;
  };
  content.addEventListener("input", updateCount);
  updateCount();
}
