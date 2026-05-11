// OPEN MODAL
const openModalBtn = document.getElementById("openModalBtn");

// CLOSE BUTTON
const closeModalBtn = document.getElementById("closeModalBtn");

// CANCEL BUTTON
const cancelModalBtn = document.getElementById("cancelModalBtn");

// MODAL
const studioModal = document.getElementById("studioModal");


// OPEN MODAL
openModalBtn.addEventListener("click", () => {
    studioModal.classList.add("active");
});


// CLOSE MODAL FUNCTION
function closeModal() {
    studioModal.classList.remove("active");
}


// CLOSE BUTTON
closeModalBtn.addEventListener("click", closeModal);


// CANCEL BUTTON
cancelModalBtn.addEventListener("click", closeModal);


// CLOSE WHEN CLICKING OUTSIDE MODAL
studioModal.addEventListener("click", (e) => {

    if (e.target === studioModal) {
        closeModal();
    }

});


// CLOSE WITH ESC KEY
document.addEventListener("keydown", (e) => {

    if (e.key === "Escape") {
        closeModal();
    }

});