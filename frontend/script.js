/* ==========================================
   AI APPLICATION MONITORING SYSTEM
   Frontend JavaScript
   ========================================== */


/* ==========================================
   1. NAVIGATION
   ========================================== */

function showSection(sectionId, event = null) {

    const sections = document.querySelectorAll(".page-section");

    // Hide all sections
    sections.forEach(section => {
        section.classList.add("hidden");
    });

    // Show the selected section
    const selectedSection = document.getElementById(sectionId);

    if (selectedSection) {
        selectedSection.classList.remove("hidden");
    } else {
        console.error("Section not found:", sectionId);
        return;
    }

    // Update page title
    const titles = {
        dashboard: "Monitoring Dashboard",
        applications: "Applications",
        incidents: "Incidents",
        rootcause: "Automated Root Cause Analysis",
        logs: "Application Logs"
    };

    const pageTitle = document.getElementById("pageTitle");

    if (pageTitle) {
        pageTitle.textContent =
            titles[sectionId] || "Monitoring Dashboard";
    }

    // Update active navigation link
    document.querySelectorAll("nav a").forEach(link => {
        link.classList.remove("active");
    });

    if (event && event.currentTarget) {
        event.currentTarget.classList.add("active");
    } else {
        const activeLink = document.querySelector(
            `nav a[onclick*="'${sectionId}'"], nav a[onclick*='"${sectionId}"']`
        );

        if (activeLink) {
            activeLink.classList.add("active");
        }
    }
}


/* ==========================================
   2. NOTIFICATIONS
   ========================================== */

let notificationTimer = null;

function showNotification(message, duration = 2500) {

    const notification = document.getElementById("notification");

    if (!notification) {
        console.warn(
            "Notification element #notification was not found."
        );
        return;
    }

    notification.textContent = message;
    notification.classList.add("show");

    if (notificationTimer) {
        clearTimeout(notificationTimer);
    }

    notificationTimer = setTimeout(() => {
        notification.classList.remove("show");
    }, duration);
}


/* ==========================================
   3. LOAD DASHBOARD DATA
   ========================================== */

async function loadDashboardData() {

    try {

        const response = await fetch(
            "http://127.0.0.1:5000/api/status"
        );

        if (!response.ok) {
            throw new Error(
                `Backend returned HTTP ${response.status}`
            );
        }

        const data = await response.json();

        console.log("Monitoring Data:", data);

        // Application count
        const applicationCount =
            document.getElementById("applicationCount");

        if (applicationCount) {
            applicationCount.textContent =
                data.applications ?? 0;
        }

        // Healthy applications
        const healthyCount =
            document.getElementById("healthyCount");

        if (healthyCount) {
            healthyCount.textContent =
                data.healthy ?? 0;
        }

        // Warning count
        const warningCount =
            document.getElementById("warningCount");

        if (warningCount) {
            warningCount.textContent =
                data.warnings ?? Math.max(
                    Number(data.issues ?? 0) - 1,
                    0
                );
        }

        // Critical count
        const criticalCount =
            document.getElementById("criticalCount");

        if (criticalCount) {
            criticalCount.textContent =
                data.critical ??
                (Number(data.issues ?? 0) > 0 ? 1 : 0);
        }

        // AI confidence
        const aiConfidence =
            document.getElementById("aiConfidence");

        if (aiConfidence) {
            aiConfidence.textContent =
                `${data.ai_confidence ?? 0}%`;
        }

        console.log(
            "Applications:",
            data.applications
        );

        console.log(
            "Healthy applications:",
            data.healthy
        );

        console.log(
            "Issues:",
            data.issues
        );

        console.log(
            "AI confidence:",
            `${data.ai_confidence ?? 0}%`
        );

        return data;

    } catch (error) {

        console.error(
            "Unable to connect to monitoring backend:",
            error.message
        );

        return null;
    }
}


/* ==========================================
   4. REFRESH DASHBOARD
   ========================================== */

async function refreshDashboard() {

    const data = await loadDashboardData();

    if (data !== null) {

        showNotification(
            "Dashboard refreshed successfully ✓"
        );

    } else {

        showNotification(
            "Backend unavailable. Check the server.",
            4000
        );
    }
}


/* ==========================================
   5. ROOT CAUSE ANALYSIS DEMO
   ========================================== */

function runAnalysis() {

    showNotification(
        "Demonstration analysis completed ✓",
        3000
    );

    console.log(
        "Demonstration root cause analysis requested."
    );

    alert(
        "Root Cause Analysis - DEMO\n\n" +

        "Problem:\n" +
        "High API response time\n\n" +

        "Probable Root Cause:\n" +
        "Database connection overload\n\n" +

        "Recommended Actions:\n" +
        "1. Check database connection pool usage.\n" +
        "2. Investigate slow database queries.\n" +
        "3. Review database timeout logs.\n" +
        "4. Monitor API response time after changes.\n\n" +

        "Note: This is a demonstration result. " +
        "Actual machine-learning analysis is not connected yet."
    );
}


/* ==========================================
   6. INITIALIZE FRONTEND
   ========================================== */

document.addEventListener("DOMContentLoaded", () => {

    console.log(
        "AI Application Monitoring frontend loaded."
    );

    loadDashboardData();

});