document.getElementById("loadBtn").addEventListener("click", async () => {
    const list = document.getElementById("studentList");
    const errorMsg = document.getElementById("errorMsg");

    list.innerHTML = "";
    errorMsg.textContent = "";

    try {
        const response = await fetch("http://127.0.0.1:8000/students");

        if (!response.ok) {
            throw new Error(`HTTP error! Status: ${response.status}`);
        }

        const students = await response.json();

        students.forEach(student => {
            const li = document.createElement("li");
            li.textContent = `${student.name}(${student.city})-${student.marks}`;
            list.appendChild(li);
        });
    } catch (error) {
        errorMsg.textContent = "Error: Could not reach the API.";
        console.error("Fetch failed:", error);
    }
});