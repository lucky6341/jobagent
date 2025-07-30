// ===== AI Data Tools JavaScript ===== //

// Global variables
let particles = [];
let canvas, ctx;

// ===== Particle System ===== //
class Particle {
  constructor(x, y) {
    this.x = x;
    this.y = y;
    this.vx = (Math.random() - 0.5) * 0.5;
    this.vy = (Math.random() - 0.5) * 0.5;
    this.size = Math.random() * 2 + 1;
    this.life = 1.0;
    this.decay = Math.random() * 0.01 + 0.005;
    this.color = `hsl(${Math.random() * 60 + 200}, 70%, 60%)`;
  }

  update() {
    this.x += this.vx;
    this.y += this.vy;
    this.life -= this.decay;
    
    // Wrap around screen edges
    if (this.x < 0) this.x = canvas.width;
    if (this.x > canvas.width) this.x = 0;
    if (this.y < 0) this.y = canvas.height;
    if (this.y > canvas.height) this.y = 0;
  }

  draw() {
    ctx.globalAlpha = this.life * 0.6;
    ctx.fillStyle = this.color;
    ctx.beginPath();
    ctx.arc(this.x, this.y, this.size, 0, Math.PI * 2);
    ctx.fill();
    
    // Add glow effect
    ctx.shadowBlur = 20;
    ctx.shadowColor = this.color;
    ctx.globalAlpha = this.life * 0.3;
    ctx.beginPath();
    ctx.arc(this.x, this.y, this.size * 2, 0, Math.PI * 2);
    ctx.fill();
    
    ctx.shadowBlur = 0;
    ctx.globalAlpha = 1;
  }

  isDead() {
    return this.life <= 0;
  }
}

// Initialize particle system
function initParticles() {
  canvas = document.getElementById('particle-canvas');
  if (!canvas) return;
  
  ctx = canvas.getContext('2d');
  
  // Set canvas size
  function resizeCanvas() {
    canvas.width = window.innerWidth;
    canvas.height = window.innerHeight;
  }
  
  resizeCanvas();
  window.addEventListener('resize', resizeCanvas);
  
  // Create initial particles
  for (let i = 0; i < 50; i++) {
    particles.push(new Particle(
      Math.random() * canvas.width,
      Math.random() * canvas.height
    ));
  }
  
  // Animation loop
  function animate() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    
    // Update and draw particles
    for (let i = particles.length - 1; i >= 0; i--) {
      const particle = particles[i];
      particle.update();
      particle.draw();
      
      if (particle.isDead()) {
        particles.splice(i, 1);
      }
    }
    
    // Add new particles occasionally
    if (Math.random() < 0.1 && particles.length < 80) {
      particles.push(new Particle(
        Math.random() * canvas.width,
        Math.random() * canvas.height
      ));
    }
    
    requestAnimationFrame(animate);
  }
  
  animate();
}

// ===== Scroll Effects ===== //
function initScrollEffects() {
  const navbar = document.querySelector('.navbar');
  const heroSection = document.querySelector('.hero');
  
  if (!navbar || !heroSection) return;
  
  window.addEventListener('scroll', () => {
    const scrolled = window.pageYOffset;
    const heroHeight = heroSection.offsetHeight;
    
    // Navbar background opacity based on scroll
    const opacity = Math.min(scrolled / (heroHeight * 0.3), 1);
    navbar.style.background = `rgba(30, 41, 59, ${0.4 + opacity * 0.4})`;
  });
}

// ===== Smooth Scrolling ===== //
function initSmoothScrolling() {
  const links = document.querySelectorAll('a[href^="#"]');
  
  links.forEach(link => {
    link.addEventListener('click', (e) => {
      e.preventDefault();
      
      const targetId = link.getAttribute('href').substring(1);
      const targetElement = document.getElementById(targetId);
      
      if (targetElement) {
        const offsetTop = targetElement.offsetTop - 80; // Account for navbar
        
        window.scrollTo({
          top: offsetTop,
          behavior: 'smooth'
        });
      }
    });
  });
}

// ===== Tool Card Interactions ===== //
function initToolCards() {
  const toolCards = document.querySelectorAll('.tool-card');
  
  toolCards.forEach(card => {
    const button = card.querySelector('.tool-action-btn');
    
    if (button) {
      button.addEventListener('click', (e) => {
        e.stopPropagation();
        const toolName = card.getAttribute('data-tool');
        
        // For now, show an alert - this will be replaced with actual tool navigation
        alert(`${toolName} tool coming soon! This will navigate to the specific tool page.`);
      });
    }
    
    // Add hover effects
    card.addEventListener('mouseenter', () => {
      card.style.transform = 'translateY(-5px)';
    });
    
    card.addEventListener('mouseleave', () => {
      card.style.transform = 'translateY(0)';
    });
  });
}

// ===== Page Overlay Height Management ===== //
function updatePageOverlay() {
  const overlay = document.getElementById('page-overlay');
  const footer = document.querySelector('.footer');
  
  if (overlay && footer) {
    const footerRect = footer.getBoundingClientRect();
    const footerTop = footerRect.top + window.pageYOffset;
    overlay.style.height = `${footerTop}px`;
  }
}

// ===== Intersection Observer for Animations ===== //
function initScrollAnimations() {
  const observerOptions = {
    threshold: 0.1,
    rootMargin: '0px 0px -50px 0px'
  };
  
  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.style.opacity = '1';
        entry.target.style.transform = 'translateY(0)';
      }
    });
  }, observerOptions);
  
  // Observe elements for animation
  const animatedElements = document.querySelectorAll('.tool-card, .feature-item');
  animatedElements.forEach(el => {
    el.style.opacity = '0';
    el.style.transform = 'translateY(20px)';
    el.style.transition = 'opacity 0.6s ease, transform 0.6s ease';
    observer.observe(el);
  });
}

// ===== Initialize Everything ===== //
document.addEventListener('DOMContentLoaded', () => {
  initParticles();
  initScrollEffects();
  initSmoothScrolling();
  initToolCards();
  updatePageOverlay();
  initScrollAnimations();
  
  // Update overlay on resize
  window.addEventListener('resize', updatePageOverlay);
  
  // Update overlay on scroll (for dynamic content)
  window.addEventListener('scroll', updatePageOverlay);
});

// ===== Utility Functions ===== //
function debounce(func, wait) {
  let timeout;
  return function executedFunction(...args) {
    const later = () => {
      clearTimeout(timeout);
      func(...args);
    };
    clearTimeout(timeout);
    timeout = setTimeout(later, wait);
  };
}

// Debounced resize handler
const debouncedResize = debounce(() => {
  updatePageOverlay();
}, 250);

window.addEventListener('resize', debouncedResize);