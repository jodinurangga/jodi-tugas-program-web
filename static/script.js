// Quantum Particle System
class QuantumParticles {
    constructor() {
        this.particles = [];
        this.container = document.createElement('div');
        this.container.className = 'particles';
        document.body.appendChild(this.container);
        this.init();
    }

    init() {
        for (let i = 0; i < 50; i++) {
            this.createParticle();
        }
    }

    createParticle() {
        const particle = document.createElement('div');
        particle.className = 'particle';
        
        const size = Math.random() * 3 + 1;
        const left = Math.random() * 100;
        const animationDuration = Math.random() * 8 + 4;
        const animationDelay = Math.random() * 5;
        
        particle.style.width = `${size}px`;
        particle.style.height = `${size}px`;
        particle.style.left = `${left}vw`;
        particle.style.animationDuration = `${animationDuration}s`;
        particle.style.animationDelay = `${animationDelay}s`;
        
        // Random color from theme
        const colors = ['#00fff0', '#b400ff', '#0066ff', '#6b21ff'];
        const color = colors[Math.floor(Math.random() * colors.length)];
        particle.style.background = color;
        particle.style.boxShadow = `0 0 ${size * 2}px ${color}`;
        
        this.container.appendChild(particle);
        this.particles.push(particle);

        // Remove particle after animation and create new one
        setTimeout(() => {
            particle.remove();
            this.particles = this.particles.filter(p => p !== particle);
            this.createParticle();
        }, (animationDuration + animationDelay) * 1000);
    }
}

// Cyber Terminal Effect
class CyberTerminal {
    constructor(element) {
        this.element = element;
        this.originalText = element.textContent;
        this.chars = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789$#@!%^&*';
        this.animate();
    }

    animate() {
        let iteration = 0;
        const interval = setInterval(() => {
            this.element.textContent = this.originalText
                .split('')
                .map((char, index) => {
                    if (index < iteration) {
                        return this.originalText[index];
                    }
                    return this.chars[Math.floor(Math.random() * this.chars.length)];
                })
                .join('');

            if (iteration >= this.originalText.length) {
                clearInterval(interval);
            }

            iteration += 1/3;
        }, 30);
    }
}

// Main Application
document.addEventListener('DOMContentLoaded', function() {
    // Initialize quantum particles
    new QuantumParticles();

    // Apply cyber terminal effect to titles
    const titles = document.querySelectorAll('.neon-text, .neon-text-section');
    titles.forEach(title => {
        new CyberTerminal(title);
    });

    // Hologram effect for cards
    const cards = document.querySelectorAll('.books-table-container, .orders-table-container, .form-container');
    cards.forEach(card => {
        card.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-5px) perspective(1000px) rotateX(5deg)';
            this.style.boxShadow = '0 25px 50px rgba(0, 255, 240, 0.3)';
        });

        card.addEventListener('mouseleave', function() {
            this.style.transform = 'translateY(0) perspective(1000px) rotateX(0)';
            this.style.boxShadow = '0 8px 32px rgba(0, 0, 0, 0.3)';
        });
    });

    // Matrix rain effect for headers
    const headers = document.querySelectorAll('.header');
    headers.forEach(header => {
        header.addEventListener('mousemove', function(e) {
            const rect = this.getBoundingClientRect();
            const x = e.clientX - rect.left;
            const y = e.clientY - rect.top;
            
            this.style.setProperty('--mouse-x', `${x}px`);
            this.style.setProperty('--mouse-y', `${y}px`);
        });
    });
});

// Enhanced Form Validation
function validateForm() {
    const name = document.getElementById('name');
    const quantity = document.getElementById('quantity');
    const address = document.getElementById('address');
    const phone = document.getElementById('phone');
    
    const fields = [name, quantity, address, phone];
    let isValid = true;

    fields.forEach(field => {
        if (!field.value.trim()) {
            showCyberError(field, 'Field ini wajib diisi');
            isValid = false;
        } else {
            clearCyberError(field);
        }
    });

    if (quantity && quantity.value < 1) {
        showCyberError(quantity, 'Jumlah buku harus minimal 1');
        isValid = false;
    }

    return isValid;
}

function validateBookForm() {
    const title = document.getElementById('title');
    const author = document.getElementById('author');
    const price = document.getElementById('price');
    const stock = document.getElementById('stock');
    
    const fields = [title, author, price, stock];
    let isValid = true;

    fields.forEach(field => {
        if (!field.value.trim()) {
            showCyberError(field, 'Field ini wajib diisi');
            isValid = false;
        } else {
            clearCyberError(field);
        }
    });

    if (price && price.value < 0) {
        showCyberError(price, 'Harga tidak boleh negatif');
        isValid = false;
    }

    if (stock && stock.value < 0) {
        showCyberError(stock, 'Stok tidak boleh negatif');
        isValid = false;
    }

    return isValid;
}

function showCyberError(field, message) {
    field.style.borderColor = '#ff3366';
    field.style.boxShadow = '0 0 15px rgba(255, 51, 102, 0.5)';
    
    let errorElement = field.parentNode.querySelector('.cyber-error');
    if (!errorElement) {
        errorElement = document.createElement('div');
        errorElement.className = 'cyber-error';
        errorElement.style.cssText = `
            color: #ff3366;
            font-size: 0.8rem;
            margin-top: 5px;
            text-shadow: 0 0 10px #ff3366;
            font-family: 'Space Mono', monospace;
        `;
        field.parentNode.appendChild(errorElement);
    }
    errorElement.textContent = message;
}

function clearCyberError(field) {
    field.style.borderColor = 'rgba(0, 255, 240, 0.2)';
    field.style.boxShadow = 'none';
    
    const errorElement = field.parentNode.querySelector('.cyber-error');
    if (errorElement) {
        errorElement.remove();
    }
}

// Quantum Notification System
function showNotification(message, type = 'success') {
    const notification = document.createElement('div');
    notification.className = `quantum-notification ${type}`;
    
    const icon = type === 'success' ? '✓' : '⚠';
    const gradient = type === 'success' 
        ? 'linear-gradient(135deg, #00ff00, #00cc00)'
        : 'linear-gradient(135deg, #ff3366, #cc0000)';
    
    notification.innerHTML = `
        <div class="notification-content">
            <span class="notification-icon">${icon}</span>
            <span class="notification-message">${message}</span>
        </div>
        <div class="notification-progress"></div>
    `;
    
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: linear-gradient(135deg, rgba(21, 21, 46, 0.95), rgba(42, 21, 67, 0.95));
        backdrop-filter: blur(20px);
        border: 1px solid rgba(0, 255, 240, 0.3);
        border-radius: 15px;
        padding: 20px;
        color: white;
        z-index: 10000;
        min-width: 300px;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.5);
        transform: translateX(400px);
        transition: transform 0.5s cubic-bezier(0.25, 0.46, 0.45, 0.94);
        overflow: hidden;
    `;
    
    const progress = notification.querySelector('.notification-progress');
    progress.style.cssText = `
        position: absolute;
        bottom: 0;
        left: 0;
        height: 3px;
        background: ${gradient};
        width: 100%;
        transform: scaleX(1);
        transform-origin: left;
        animation: progressShrink 3s linear forwards;
    `;
    
    document.body.appendChild(notification);
}