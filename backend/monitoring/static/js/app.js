let myChart = null; // Variable globale pour stocker le graphique

document.addEventListener('DOMContentLoaded', () => {
    
    // --- 1. INITIALISATION DU GRAPHIQUE (Chart.js) ---
    const ctx = document.getElementById('networkChart').getContext('2d');
    
    myChart = new Chart(ctx, {
        type: 'doughnut', // Forme en beignet
        data: {
            labels: ['En ligne', 'Hors ligne', 'Avertissement'],
            datasets: [{
                data: [0, 0, 0], // Données vides au démarrage
                backgroundColor: [
                    '#22c55e', // Vert
                    '#ef4444', // Rouge
                    '#f59e0b'  // Orange
                ],
                borderWidth: 0,
                hoverOffset: 4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { position: 'bottom' }
            }
        }
    });

    // --- 2. GESTION DES ONGLETS ---
    const tabs = document.querySelectorAll('.tab-btn');
    const contents = document.querySelectorAll('.tab-content');

    tabs.forEach(tab => {
        tab.addEventListener('click', () => {
            tabs.forEach(t => t.classList.remove('active'));
            contents.forEach(c => c.classList.remove('active'));

            tab.classList.add('active');
            const targetId = tab.getAttribute('data-tab') + '-tab';
            document.getElementById(targetId).classList.add('active');
        });
    });

    // --- 3. CHARGEMENT INITIAL DES DONNÉES ---
    fetchDashboardStats();
    fetchDevices();

    // Bouton Rafraîchir
    document.getElementById('refreshBtn').addEventListener('click', () => {
        const btn = document.getElementById('refreshBtn');
        btn.innerHTML = '🔄 Chargement...';
        
        Promise.all([fetchDashboardStats(), fetchDevices()]).then(() => {
            btn.innerHTML = '🔄 Rafraîchir';
        });
    });

    // --- 4. FORMULAIRE D'AJOUT ---
    const form = document.getElementById('addDeviceForm');
    if(form) {
        form.addEventListener('submit', async (e) => {
            e.preventDefault();
            const data = {
                name: document.getElementById('deviceName').value,
                ip_address: document.getElementById('deviceIP').value,
                device_type: document.getElementById('deviceType').value,
                location: document.getElementById('deviceLocation').value,
                is_active: document.getElementById('deviceActive').checked
            };

            try {
                const response = await fetch('/api/devices/', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json', 'X-CSRFToken': getCookie('csrftoken') },
                    body: JSON.stringify(data)
                });

                if(response.ok) {
                    alert('Équipement ajouté avec succès !');
                    form.reset();
                    document.querySelector('[data-tab="devices"]').click(); 
                    fetchDevices();
                    fetchDashboardStats();
                } else {
                    alert('Erreur lors de l\'ajout. Vérifiez l\'IP.');
                }
            } catch (error) {
                console.error('Erreur:', error);
            }
        });
    }
});

// --- FONCTIONS ---

async function fetchDashboardStats() {
    try {
        const response = await fetch('/api/devices/dashboard_stats/');
        const data = await response.json();
        
        // Mise à jour des compteurs
        document.getElementById('totalDevices').textContent = data.total_devices;
        document.getElementById('onlineDevices').textContent = data.online;
        document.getElementById('offlineDevices').textContent = data.offline;
        document.getElementById('warningDevices').textContent = data.warning;
        document.getElementById('activeAlerts').textContent = data.active_alerts;

        // Mise à jour du graphique
        if (myChart) {
            myChart.data.datasets[0].data = [data.online, data.offline, data.warning];
            myChart.update();
        }

    } catch (error) {
        console.error("Erreur stats:", error);
    }
}

async function fetchDevices() {
    const tbody = document.getElementById('devicesTableBody');
    tbody.innerHTML = '<tr><td colspan="8" class="loading">Chargement...</td></tr>';

    try {
        const response = await fetch('/api/devices/');
        const devices = await response.json();
        
        tbody.innerHTML = '';
        if(devices.length === 0) {
            tbody.innerHTML = '<tr><td colspan="8" style="text-align:center">Aucun équipement trouvé.</td></tr>';
            return;
        }

        devices.forEach(device => {
            // Affichage basique (à connecter au vrai statut plus tard)
            let badge = '<span class="badge badge-warning">En attente</span>';
            
            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td><strong>${device.name}</strong></td>
                <td>${device.ip_address}</td>
                <td>${device.device_type}</td>
                <td>${device.location}</td>
                <td>${badge}</td>
                <td>-</td>
                <td>-</td>
                <td><button class="btn btn-sm">Détails</button></td>
            `;
            tbody.appendChild(tr);
        });
    } catch (error) {
        tbody.innerHTML = '<tr><td colspan="8">Erreur de connexion au serveur</td></tr>';
    }
}

function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}