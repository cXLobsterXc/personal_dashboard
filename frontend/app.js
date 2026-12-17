
const API_URL = "http://192.168.0.105:8000";

let token = localStorage.getItem("access_token");
let habits = [];
let currentDate = new Date();
let selectedDate = new Date();
let isRegisterMode = false;

const $ = (id) => document.getElementById(id);


// ОБЩИЕ ФУНКЦИИ

function getDateString(date) {
    const year = date.getFullYear();
    const month = String(date.getMonth() + 1).padStart(2, "0");
    const day = String(date.getDate()).padStart(2, "0");

    return `${year}-${month}-${day}`;
}

function showError(message) {
    alert(message);
}

async function apiRequest(path, options = {}) {
    const headers = {
        ...(options.headers || {}),
    };

    if (token) {
        headers.Authorization = `Bearer ${token}`;
    }

    if (options.body) {
        headers["Content-Type"] = "application/json";
    }

    const response = await fetch(`${API_URL}${path}`, {
        ...options,
        headers,
    });

    if (!response.ok) {
        const error = await response.json().catch(() => ({}));
        throw new Error(error.detail || "Произошла ошибка");
    }

    if (response.status === 204) {
        return null;
    }

    return response.json();
}


// ДАТА В ШАПКЕ

function updateTodayLabel() {
    $("todayLabel").textContent = new Date().toLocaleDateString(
        "ru-RU",
        {
            day: "numeric",
            month: "long",
            year: "numeric",
        }
    );
}


// КАЛЕНДАРЬ

function renderCalendar() {
    const year = currentDate.getFullYear();
    const month = currentDate.getMonth();

    const monthName = currentDate.toLocaleDateString(
        "ru-RU",
        {
            month: "long",
            year: "numeric",
        }
    );

    $("monthLabel").textContent =
        monthName.charAt(0).toUpperCase() + monthName.slice(1);

    const grid = $("calendarGrid");
    grid.innerHTML = "";

    const weekdays = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"];

    weekdays.forEach((day) => {
        const cell = document.createElement("div");
        cell.className = "calendar-day weekday";
        cell.textContent = day;
        grid.appendChild(cell);
    });

    const firstDay = new Date(year, month, 1);
    let offset = firstDay.getDay() - 1;

    if (offset < 0) {
        offset = 6;
    }

    for (let i = 0; i < offset; i++) {
        const empty = document.createElement("div");
        grid.appendChild(empty);
    }

    const daysInMonth = new Date(year, month + 1, 0).getDate();
    const today = getDateString(new Date());

    for (let day = 1; day <= daysInMonth; day++) {
        const date = new Date(year, month, day);
        const dateString = getDateString(date);

        const button = document.createElement("button");
        button.className = "calendar-day";
        button.textContent = day;

        if (dateString === today) {
            button.classList.add("today");
        }

        if (dateString === getDateString(selectedDate)) {
            button.classList.add("selected");
        }

        button.addEventListener("click", () => {
            selectedDate = date;

            renderCalendar();
            updateSelectedDate();
            loadHabits();
        });

        grid.appendChild(button);
    }

    updateSelectedDate();
}

function updateSelectedDate() {
    $("selectedDate").textContent =
        "Выбранный день: " +
        selectedDate.toLocaleDateString("ru-RU", {
            day: "numeric",
            month: "long",
            year: "numeric",
        });
}

$("prevMonth").addEventListener("click", () => {
    currentDate.setMonth(currentDate.getMonth() - 1);
    renderCalendar();
});

$("nextMonth").addEventListener("click", () => {
    currentDate.setMonth(currentDate.getMonth() + 1);
    renderCalendar();
});


// ПРИВЫЧКИ

async function loadHabits() {
    if (!token) {
        habits = [];
        renderHabits();
        return;
    }

    try {
        const habitsData = await apiRequest("/habits/");
        const date = getDateString(selectedDate);

        habits = await Promise.all(
            habitsData.map(async (habit) => {
                const logsData = await apiRequest(
                    `/habits/${habit.id}/logs?start_date=${date}&end_date=${date}`
                );

                const log = logsData.find(
                    (item) => item.log_date === date
                );

                return {
                    ...habit,
                    completed: log ? log.is_completed : false,
                };
            })
        );

        renderHabits();

    } catch (error) {
        $("habitList").textContent =
            "Не удалось загрузить привычки: " + error.message;
    }
}

function renderHabits() {
    const list = $("habitList");
    list.innerHTML = "";

    $("habitCount").textContent = habits.length;

    const completed = habits.filter(
        (habit) => habit.completed
    ).length;

    $("completedCount").textContent =
        `${completed}/${habits.length}`;

    habits.forEach((habit) => {
        const row = document.createElement("div");
        row.className = "habit-item";

        const label = document.createElement("label");
        const checkbox = document.createElement("input");

        checkbox.type = "checkbox";
        checkbox.checked = Boolean(habit.completed);

        if (checkbox.checked) {
            row.classList.add("completed");
        }

        const title = document.createElement("span");
        title.className = "habit-title";
        title.textContent = habit.title;

        checkbox.addEventListener("change", async () => {
            const newValue = checkbox.checked;

            try {
                await apiRequest(`/habits/${habit.id}/logs`, {
                    method: "POST",
                    body: JSON.stringify({
                        habit_id: habit.id,
                        log_date: getDateString(selectedDate),
                        is_completed: newValue,
                    }),
                });

                habit.completed = newValue;
                renderHabits();

            } catch (error) {
                checkbox.checked = !newValue;
                showError(error.message);
            }
        });

        label.append(checkbox, title);

        const deleteButton = document.createElement("button");
        deleteButton.className = "delete-habit";
        deleteButton.textContent = "×";
        deleteButton.title = "Удалить привычку";

        deleteButton.addEventListener("click", async () => {
            try {
                await apiRequest(`/habits/${habit.id}`, {
                    method: "DELETE",
                });

                habits = habits.filter(
                    (item) => item.id !== habit.id
                );

                renderHabits();

            } catch (error) {
                showError(error.message);
            }
        });

        row.append(label, deleteButton);
        list.appendChild(row);
    });

    if (!habits.length) {
        list.innerHTML =
            '<div class="empty-state">Пока привычек нет. Добавьте первую!</div>';
    }
}

$("showHabitForm").addEventListener("click", () => {
    $("habitForm").classList.toggle("hidden");
});

$("habitForm").addEventListener("submit", async (event) => {
    event.preventDefault();

    if (!token) {
        showError("Сначала войдите в аккаунт.");
        return;
    }

    const title = $("habitTitle").value.trim();

    if (!title) {
        return;
    }

    try {
        await apiRequest("/habits/", {
            method: "POST",
            body: JSON.stringify({ title }),
        });

        $("habitTitle").value = "";
        $("habitForm").classList.add("hidden");

        await loadHabits();

    } catch (error) {
        showError(error.message);
    }
});


// УСТАНОВКА ДНЯ

$("dayButton").addEventListener("click", async () => {
    if (!token) {
        showError("Сначала войдите в аккаунт.");
        return;
    }

    try {
        const result = await apiRequest(
            `/day/?selected_date=${getDateString(selectedDate)}`
        );

        $("dayResult").textContent = result.message;

    } catch (error) {
        showError(error.message);
    }
});


// ТАРО

$("tarotButton").addEventListener("click", async () => {
    if (!token) {
        showError("Сначала войдите в аккаунт.");
        return;
    }

    try {
        const result = await apiRequest(
            `/tarot/?selected_date=${getDateString(selectedDate)}`
        );

        $("tarotResult").textContent =
            `${result.card}: ${result.meaning}`;

    } catch (error) {
        showError(error.message);
    }
});


// КУБИК

$("diceButton").addEventListener("click", async () => {
    if (!token) {
        showError("Сначала войдите в аккаунт.");
        return;
    }

    try {
        const result = await apiRequest("/dice/roll", {
            method: "POST",
        });

        $("diceResult").textContent = result.message;

    } catch (error) {
        showError(error.message);
    }
});


// НОВОСТИ

async function loadNews() {
    if (!token) {
        $("newsList").innerHTML =
            '<div class="empty-state">Войдите в аккаунт, чтобы загрузить новости.</div>';
        return;
    }

    $("newsList").innerHTML =
        '<div class="empty-state">Загружаем новости...</div>';

    try {
        const news = await apiRequest("/news/");

        $("newsList").innerHTML = "";

        if (!news.length) {
            $("newsList").innerHTML =
                '<div class="empty-state">Пока новостей нет.</div>';
            return;
        }

        news.forEach((item) => {
            const article = document.createElement("article");
            article.className = "news-item";

            const title = document.createElement("h3");
            title.textContent = item.title;

            const description = document.createElement("p");
            description.textContent = item.description || "";

            const meta = document.createElement("div");
            meta.className = "news-meta";
            meta.textContent = item.source;

            const reason = document.createElement("p");
            reason.textContent = item.reason || "";

            const link = document.createElement("a");
            link.className = "news-link";
            link.href = item.url;
            link.target = "_blank";
            link.rel = "noopener noreferrer";
            link.textContent = "Читать новость →";

            const reactions = document.createElement("div");
            reactions.className = "news-reactions";

            const interesting = document.createElement("button");
            interesting.textContent = "👍 Интересно";

            const notInteresting = document.createElement("button");
            notInteresting.textContent = "👎 Не интересно";

            interesting.addEventListener("click", () => {
                sendFeedback(item.id, true);
            });

            notInteresting.addEventListener("click", () => {
                sendFeedback(item.id, false);
            });

            reactions.append(interesting, notInteresting);

            article.append(
                title,
                description,
                meta,
                reason,
                link,
                reactions
            );

            $("newsList").appendChild(article);
        });

    } catch (error) {
        $("newsList").textContent =
            "Не удалось загрузить новости: " + error.message;
    }
}

async function sendFeedback(newsId, isInteresting) {
    try {
        await apiRequest("/news/feedback", {
            method: "POST",
            body: JSON.stringify({
                news_id: newsId,
                is_interesting: isInteresting,
            }),
        });

        await loadNews();

    } catch (error) {
        showError(error.message);
    }
}

$("refreshNews").addEventListener("click", loadNews);


// ПРОФИЛЬ

async function loadProfile() {
    if (!token) {
        return;
    }

    try {
        const profile = await apiRequest("/profile/");

        $("birthDate").value = profile.birth_date || "";

        $("interests").value =
            (profile.interests || []).join(", ");

        $("profileInfo").textContent = profile.age !== null
            ? `Возраст: ${profile.age} · Знак зодиака: ${profile.zodiac_sign || "не определён"}`
            : "Укажите дату рождения, чтобы узнать возраст и знак зодиака.";

        $("sidebarEmail").textContent = profile.email;

    } catch (error) {
        $("profileInfo").textContent =
            "Не удалось загрузить профиль: " + error.message;
    }
}

$("profileForm").addEventListener("submit", async (event) => {
    event.preventDefault();

    if (!token) {
        showError("Сначала войдите в аккаунт.");
        return;
    }

    const birthDate = $("birthDate").value || null;

    const interests = $("interests").value
        .split(",")
        .map((item) => item.trim())
        .filter((item) => item.length > 0);

    try {
        const profile = await apiRequest("/profile/", {
            method: "PATCH",
            body: JSON.stringify({
                birth_date: birthDate,
                interests: interests,
            }),
        });

        $("profileInfo").textContent = profile.age !== null
            ? `Возраст: ${profile.age} · Знак зодиака: ${profile.zodiac_sign || "не определён"}`
            : "Профиль сохранён. Укажите дату рождения.";

        showError("Профиль успешно сохранён!");

    } catch (error) {
        showError(error.message);
    }
});


// ВХОД И РЕГИСТРАЦИЯ

function updateAuthMode() {
    $("authTitle").textContent = isRegisterMode
        ? "Создайте аккаунт"
        : "Добро пожаловать!";

    $("authDescription").textContent = isRegisterMode
        ? "Зарегистрируйтесь, чтобы создать своё пространство."
        : "Войдите, чтобы открыть свой кабинет.";

    $("authSubmit").textContent = isRegisterMode
        ? "Зарегистрироваться"
        : "Войти";

    $("authSwitch").childNodes[0].textContent = isRegisterMode
        ? "Уже есть аккаунт? "
        : "Нет аккаунта? ";

    $("authToggle").textContent = isRegisterMode
        ? "Войти"
        : "Зарегистрироваться";

    $("authMessage").textContent = "";
}

$("authToggle").addEventListener("click", () => {
    isRegisterMode = !isRegisterMode;
    updateAuthMode();
});

$("authForm").addEventListener("submit", async (event) => {
    event.preventDefault();

    const email = $("authEmail").value.trim();
    const password = $("authPassword").value;

    const message = $("authMessage");
    const submitButton = $("authSubmit");

    submitButton.disabled = true;
    message.textContent = "Подождите...";

    try {
        if (isRegisterMode) {
            await apiRequest("/auth/register", {
                method: "POST",
                body: JSON.stringify({
                    email,
                    password,
                }),
            });
        }

        const result = await apiRequest("/auth/login", {
            method: "POST",
            body: JSON.stringify({
                email,
                password,
            }),
        });

        token = result.access_token;

        localStorage.setItem("access_token", token);

        $("authOverlay").classList.add("hidden");

        $("sidebarEmail").textContent = email;

        $("authPassword").value = "";
        message.textContent = "";

        await loadHabits();
        await loadNews();
        await loadProfile();

    } catch (error) {
        message.textContent = error.message;

    } finally {
        submitButton.disabled = false;
    }
});


// ВЫХОД

$("logoutButton").addEventListener("click", () => {
    token = null;

    localStorage.removeItem("access_token");

    $("authOverlay").classList.remove("hidden");

    $("sidebarEmail").textContent = "Мой профиль";

    habits = [];
    renderHabits();

    $("newsList").innerHTML =
        '<div class="empty-state">Войдите в аккаунт, чтобы загрузить новости.</div>';
});


// ЗАПУСК ПРИЛОЖЕНИЯ

updateTodayLabel();
renderCalendar();
updateAuthMode();

if (token) {
    $("authOverlay").classList.add("hidden");

    loadHabits();
    loadNews();
    loadProfile();

} else {
    $("authOverlay").classList.remove("hidden");
}

