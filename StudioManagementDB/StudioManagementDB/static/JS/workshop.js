const openBtn = document.getElementById("open-add-workshop");
const closeBtn = document.getElementById("close-modal");
const cancelBtn = document.getElementById("cancel-modal");

const modal = document.getElementById("modal");
const backdrop = document.getElementById("backdrop");

function openModal() {
  modal.classList.add("open");
  backdrop.classList.add("show");
}

function closeModal() {
  modal.classList.remove("open");
  backdrop.classList.remove("show");
}

openBtn.addEventListener("click", openModal);
closeBtn.addEventListener("click", closeModal);
cancelBtn.addEventListener("click", closeModal);
backdrop.addEventListener("click", closeModal);