// ===== TechyVia JavaScript ===== //

// Global variables
let currentTestimonial = 2;
let tvParticles = [];
let canvas, ctx;

// Testimonials data
const testimonials = [
  {
    text: "TechyVia's Python tutorials helped me transition from a business analyst to a data engineer in just 6 months. The clear explanations and practical examples made all the difference.",
    author: "Soundarya",
    role: "Data Engineer",
    avatar: "SJ"
  },
  {
    text: "The SQL resources on TechyVia are exceptional. I've significantly improved my query optimization skills and database design knowledge thanks to their detailed guides.",
    author: "Krishna",
    role: "Database Administrator",
    avatar: "KR"
  },
  {
    text: "From zero to hero in machine learning! The structured learning path and mentorship program accelerated my career beyond expectations.",
    author: "Priya Patel",
    role: "Data Scientist at Google",
    avatar: "PP"
  }
];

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
    this.color = `hsl(${Math.random() * 60 + 180}, 70%, 60%)`;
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

function initParticles() {
  canvas = document.getElementById('particle-canvas');
  if (!canvas) return;
  
  ctx = canvas.getContext('2d');
  resizeCanvas();
  
  // Create initial particles
  for (let i = 0; i < 50; i++) {
    tvParticles.push(new Particle(
      Math.random() * canvas.width,
      Math.random() * canvas.height
    ));
  }
  
  animateParticles();
}

function resizeCanvas() {
  if (!canvas) return;
  canvas.width = window.innerWidth;
  canvas.height = window.innerHeight;
}

function animateParticles() {
  if (!canvas || !ctx) return;
  
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  
  // Update and draw particles
  for (let i = tvParticles.length - 1; i >= 0; i--) {
    tvParticles[i].update();
    tvParticles[i].draw();
    
    if (tvParticles[i].isDead()) {
      tvParticles.splice(i, 1);
    }
  }
  
  // Add new particles occasionally
  if (tvParticles.length < 50 && Math.random() < 0.1) {
    tvParticles.push(new Particle(
      Math.random() * canvas.width,
      Math.random() * canvas.height
    ));
  }
  
  requestAnimationFrame(animateParticles);
}

// ===== Navigation Functions ===== //
// function initNavigation() {
//   const navbar = document.getElementById('navbar');
//   const navToggle = document.getElementById('nav-toggle');
//   const navMenu = document.getElementById('nav-menu');
//   // Navbar scroll effect
//   window.addEventListener('scroll', () => {
//     if (window.scrollY > 100) {
//       navbar.classList.add('scrolled');
//     } else {
//       navbar.classList.remove('scrolled');
//     }
//     updateScrollProgress();
//   });
//   // Mobile menu toggle
//   if (navToggle && navMenu) {
//     navToggle.addEventListener('click', () => {
//       navToggle.classList.toggle('active');
//       navMenu.classList.toggle('active');
//     });
//     // Close mobile menu when clicking on links
//     navMenu.addEventListener('click', (e) => {
//       if (e.target.tagName === 'A') {
//         navToggle.classList.remove('active');
//         navMenu.classList.remove('active');
//       }
//     });
//   }
// }

function updateScrollProgress() {
  const scrollProgress = document.querySelector('.scroll-progress-bar');
  if (!scrollProgress) return;
  
  const windowHeight = window.innerHeight;
  const documentHeight = document.documentElement.scrollHeight - windowHeight;
  const scrolled = window.scrollY;
  const progress = (scrolled / documentHeight) * 100;
  
  scrollProgress.style.width = `${Math.min(progress, 100)}%`;
}

// ===== Smooth Scrolling ===== //
function scrollToSection(sectionId) {
  const element = document.getElementById(sectionId);
  if (element) {
    const navbarHeight = document.querySelector('.navbar').offsetHeight;
    const elementPosition = element.offsetTop - navbarHeight - 20;
    
    window.scrollTo({
      top: elementPosition,
      behavior: 'smooth'
    });
  }
}

// ===== Animation on Scroll ===== //
function initScrollAnimations() {
  const observerOptions = {
    threshold: 0.1,
    rootMargin: '0px 0px -50px 0px'
  };
  
  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.classList.add('visible');
      }
    });
  }, observerOptions);
  
  // Observe all elements with animate-on-scroll class
  document.querySelectorAll('.animate-on-scroll').forEach(el => {
    observer.observe(el);
  });
}

// ===== Code Editor Functions ===== //
// Interactive coding section removed

// ===== Testimonials Functions ===== //
function showTestimonial(index) {
  if (index < 0 || index >= testimonials.length) return;
  
  currentTestimonial = index;
  const testimonial = testimonials[index];
  
  // Update content
  const textElement = document.getElementById('testimonial-text');
  const nameElement = document.getElementById('author-name');
  const roleElement = document.getElementById('author-role');
  const avatarElement = document.getElementById('author-avatar');
  
  if (textElement) textElement.textContent = testimonial.text;
  if (nameElement) nameElement.textContent = testimonial.author;
  if (roleElement) roleElement.textContent = testimonial.role;
  if (avatarElement) avatarElement.textContent = testimonial.avatar;
  
  // Update dots
  document.querySelectorAll('.testimonial-dots .dot').forEach((dot, i) => {
    dot.classList.toggle('active', i === index);
  });
}

function initTestimonials() {
  // Auto-rotate testimonials
  setInterval(() => {
    currentTestimonial = (currentTestimonial + 1) % testimonials.length;
    showTestimonial(currentTestimonial);
  }, 5000);
}

// Enhanced Contact Form and Lead Magnet Functionality
function initContactForm() {
  const form = document.getElementById('download-form');
  if (!form) return;
  
  form.addEventListener('submit', async function(e) {
    e.preventDefault();
    
    const formData = new FormData(form);
    const name = formData.get('name') || document.getElementById('name').value;
    const email = formData.get('email') || document.getElementById('email').value;
    const careerGoal = formData.get('career-goal') || document.getElementById('career-goal').value;
    
    if (!name || !email) {
      showNotification('Please fill in all required fields.', 'error');
      return;
    }
    
    // Show loading state
    const submitBtn = form.querySelector('button[type="submit"]');
    const originalText = submitBtn.innerHTML;
    submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Processing...';
    submitBtn.disabled = true;
    
    try {
      // Simulate API call (replace with actual endpoint)
      await new Promise(resolve => setTimeout(resolve, 2000));
      
      // Show success message and trigger download
      showNotification('🎉 Your free kit is ready! Check your email for download link.', 'success');
      
      // Trigger download (you can replace this with actual file download)
      triggerLeadMagnetDownload();
      
      // Reset form
      form.reset();
      
    } catch (error) {
      showNotification('Something went wrong. Please try again.', 'error');
    } finally {
      submitBtn.innerHTML = originalText;
      submitBtn.disabled = false;
    }
  });
}

function triggerLeadMagnetDownload() {
  // Create a temporary download link
  const link = document.createElement('a');
  link.href = '#'; // Replace with actual file URL
  link.download = 'TechyVia_Career_Starter_Kit.pdf';
  link.style.display = 'none';
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
}

// Enhanced Notification System
function showNotification(message, type = 'success') {
  const notification = document.createElement('div');
  notification.className = `notification notification-${type}`;
  notification.innerHTML = `
    <div class="notification-content">
      <i class="fas fa-${type === 'success' ? 'check-circle' : 'exclamation-circle'}"></i>
      <span>${message}</span>
    </div>
    <button class="notification-close">
      <i class="fas fa-times"></i>
    </button>
  `;
  
  // Add styles
  notification.style.cssText = `
    position: fixed;
    top: 20px;
    right: 20px;
    background: ${type === 'success' ? 'var(--success-green)' : '#EF4444'};
    color: white;
    padding: 1rem 1.5rem;
    border-radius: 8px;
    box-shadow: 0 10px 30px rgba(0,0,0,0.3);
    z-index: 10000;
    display: flex;
    align-items: center;
    gap: 1rem;
    max-width: 400px;
    animation: slideInRight 0.3s ease;
  `;
  
  document.body.appendChild(notification);
  
  // Auto remove after 5 seconds
  setTimeout(() => {
    notification.style.animation = 'slideOutRight 0.3s ease';
    setTimeout(() => {
      if (notification.parentNode) {
        notification.parentNode.removeChild(notification);
      }
    }, 300);
  }, 5000);
  
  // Close button functionality
  const closeBtn = notification.querySelector('.notification-close');
  closeBtn.addEventListener('click', () => {
    notification.style.animation = 'slideOutRight 0.3s ease';
    setTimeout(() => {
      if (notification.parentNode) {
        notification.parentNode.removeChild(notification);
      }
    }, 300);
  });
}

// ===== Back to Top Button ===== //
function initBackToTop() {
  const backToTopButton = document.getElementById('back-to-top');
  if (!backToTopButton) return;
  
  window.addEventListener('scroll', () => {
    if (window.scrollY > 300) {
      backToTopButton.classList.add('visible');
    } else {
      backToTopButton.classList.remove('visible');
    }
  });
  
  backToTopButton.addEventListener('click', () => {
    window.scrollTo({
      top: 0,
      behavior: 'smooth'
    });
  });
}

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

function throttle(func, limit) {
  let inThrottle;
  return function() {
    const args = arguments;
    const context = this;
    if (!inThrottle) {
      func.apply(context, args);
      inThrottle = true;
      setTimeout(() => inThrottle = false, limit);
    }
  }
}

// ===== Keyboard Navigation ===== //
function initKeyboardNavigation() {
  document.addEventListener('keydown', (e) => {
    // ESC key closes mobile menu
    if (e.key === 'Escape') {
      const navToggle = document.getElementById('nav-toggle');
      const navMenu = document.getElementById('nav-menu');
      
      if (navToggle && navMenu && navMenu.classList.contains('active')) {
        navToggle.classList.remove('active');
        navMenu.classList.remove('active');
      }
    }
    
    // Arrow keys for testimonials
    if (e.key === 'ArrowLeft') {
      const newIndex = (currentTestimonial - 1 + testimonials.length) % testimonials.length;
      showTestimonial(newIndex);
    } else if (e.key === 'ArrowRight') {
      const newIndex = (currentTestimonial + 1) % testimonials.length;
      showTestimonial(newIndex);
    }
  });
}

// ===== Performance Monitoring ===== //
function initPerformanceMonitoring() {
  // Monitor page load performance
  window.addEventListener('load', () => {
    if ('performance' in window) {
      const loadTime = performance.now();
      console.log(`TechyVia loaded in ${loadTime.toFixed(2)}ms`);
    }
  });
  
  // Monitor scroll performance
  let isScrolling = false;
  const optimizedScroll = throttle(() => {
    updateScrollProgress();
  }, 16); // 60fps
  
  window.addEventListener('scroll', optimizedScroll);
}

// ===== Accessibility Enhancements ===== //
function initAccessibility() {
  // Add focus indicators for keyboard navigation
  const focusableElements = document.querySelectorAll('a, button, input, textarea, select');
  
  focusableElements.forEach(element => {
    element.addEventListener('focus', () => {
      element.style.outline = '2px solid var(--primary)';
      element.style.outlineOffset = '2px';
    });
    
    element.addEventListener('blur', () => {
      element.style.outline = '';
      element.style.outlineOffset = '';
    });
  });
  
  // Announce page changes for screen readers
  const announcePageChange = (message) => {
    const announcement = document.createElement('div');
    announcement.setAttribute('aria-live', 'polite');
    announcement.setAttribute('aria-atomic', 'true');
    announcement.style.position = 'absolute';
    announcement.style.left = '-10000px';
    announcement.textContent = message;
    document.body.appendChild(announcement);
    
    setTimeout(() => {
      document.body.removeChild(announcement);
    }, 1000);
  };
}

// ===== Error Handling ===== //
function initErrorHandling() {
  window.addEventListener('error', (e) => {
    console.error('TechyVia Error:', e.error);
    
    // Show user-friendly error message for critical errors
    if (e.error && e.error.stack && e.error.stack.includes('critical')) {
      showNotification('Something went wrong. Please refresh the page.', 'error');
    }
  });
  
  window.addEventListener('unhandledrejection', (e) => {
    console.error('TechyVia Promise Rejection:', e.reason);
  });
}

// Enhanced Scroll Animations with Intersection Observer
function initEnhancedScrollAnimations() {
  const observerOptions = {
    threshold: 0.1,
    rootMargin: '0px 0px -50px 0px'
  };
  
  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.classList.add('visible');
      }
    });
  }, observerOptions);
  
  // Observe all animate-on-scroll elements
  document.querySelectorAll('.animate-on-scroll').forEach(el => {
    observer.observe(el);
  });
}

// Enhanced Feature Card Interactions
function initFeatureCardInteractions() {
  // No animations - cards are completely static
  return;
}

// Enhanced Statistics Counter Animation
function initStatisticsCounters() {
  const statItems = document.querySelectorAll('.stat-item h3');
  
  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        const target = entry.target;
        const finalValue = target.textContent;
        const numericValue = parseInt(finalValue.replace(/[^\d]/g, ''));
        
        if (!isNaN(numericValue)) {
          animateCounter(target, 0, numericValue, 2000);
        }
      }
    });
  }, { threshold: 0.5 });
  
  statItems.forEach(stat => observer.observe(stat));
}

function animateCounter(element, start, end, duration) {
  const startTime = performance.now();
  const originalText = element.textContent;
  const suffix = originalText.replace(/[\d,]/g, '');
  
  function updateCounter(currentTime) {
    const elapsed = currentTime - startTime;
    const progress = Math.min(elapsed / duration, 1);
    
    const current = Math.floor(start + (end - start) * progress);
    element.textContent = current.toLocaleString() + suffix;
    
    if (progress < 1) {
      requestAnimationFrame(updateCounter);
    }
  }
  
  requestAnimationFrame(updateCounter);
}

// Enhanced Mobile Navigation
function initEnhancedMobileNav() {
  const navToggle = document.getElementById('nav-toggle');
  const navMenu = document.getElementById('nav-menu');
  
  if (navToggle && navMenu) {
    navToggle.addEventListener('click', function() {
      this.classList.toggle('active');
      navMenu.classList.toggle('active');
      
      // Prevent body scroll when menu is open
      if (navMenu.classList.contains('active')) {
        document.body.style.overflow = 'hidden';
      } else {
        document.body.style.overflow = '';
      }
    });
    
    // Close menu when clicking on a link
    const navLinks = navMenu.querySelectorAll('.nav-link');
    navLinks.forEach(link => {
      link.addEventListener('click', () => {
        navToggle.classList.remove('active');
        navMenu.classList.remove('active');
        document.body.style.overflow = '';
      });
    });
  }
}

// Floating Action Button Functionality
function initFAB() {
  const fabButton = document.getElementById('fab-button');
  const fabMenu = document.getElementById('fab-menu');
  
  if (fabButton && fabMenu) {
    fabButton.addEventListener('click', function() {
      this.classList.toggle('active');
      fabMenu.classList.toggle('active');
    });
    
    // Close menu when clicking outside
    document.addEventListener('click', function(e) {
      if (!fabButton.contains(e.target) && !fabMenu.contains(e.target)) {
        fabButton.classList.remove('active');
        fabMenu.classList.remove('active');
      }
    });
  }
}

// Section Progress Indicator
function initSectionProgress() {
  const progressDots = document.querySelectorAll('.progress-dot');
  const sections = document.querySelectorAll('section[id]');
  
  function updateProgress() {
    const scrollPosition = window.scrollY + window.innerHeight / 2;
    
    sections.forEach((section, index) => {
      const sectionTop = section.offsetTop;
      const sectionHeight = section.offsetHeight;
      const sectionId = section.id;
      
      if (scrollPosition >= sectionTop && scrollPosition < sectionTop + sectionHeight) {
        progressDots.forEach(dot => dot.classList.remove('active'));
        const activeDot = document.querySelector(`[data-section="${sectionId}"]`);
        if (activeDot) activeDot.classList.add('active');
      }
    });
  }
  
  // Update on scroll
  window.addEventListener('scroll', throttle(updateProgress, 100));
  
  // Click to scroll to section
  progressDots.forEach(dot => {
    dot.addEventListener('click', function() {
      const sectionId = this.getAttribute('data-section');
      const section = document.getElementById(sectionId);
      if (section) {
        section.scrollIntoView({ behavior: 'smooth' });
      }
    });
  });
  
  // Initial update
  updateProgress();
}

// Enhanced Testimonials Carousel
function initTestimonialsCarousel() {
  const track = document.querySelector('.testimonials-track');
  if (!track) return;
  
  // Clone testimonials for seamless loop
  const testimonials = track.querySelectorAll('.testimonial-card');
  testimonials.forEach(card => {
    const clone = card.cloneNode(true);
    track.appendChild(clone);
  });
  
  // Pause on hover
  const carousel = document.querySelector('.testimonials-carousel');
  if (carousel) {
    carousel.addEventListener('mouseenter', () => {
      track.style.animationPlayState = 'paused';
    });
    
    carousel.addEventListener('mouseleave', () => {
      track.style.animationPlayState = 'running';
    });
  }
}

// Enhanced Statistics Counter with Intersection Observer
function initEnhancedStatisticsCounters() {
  const statItems = document.querySelectorAll('.stat-item h3');
  
  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        const target = entry.target;
        const finalValue = target.textContent;
        const numericValue = parseInt(finalValue.replace(/[^\d]/g, ''));
        
        if (!isNaN(numericValue)) {
          animateCounter(target, 0, numericValue, 2000);
          observer.unobserve(target); // Only animate once
        }
      }
    });
  }, { threshold: 0.5 });
  
  statItems.forEach(stat => observer.observe(stat));
}

// Enhanced Feature Card Interactions with 3D Effect
function initEnhancedFeatureInteractions() {
  // All 3D animations removed for clean, professional appearance
  return;
}

// Initialize all enhanced functionality
document.addEventListener('DOMContentLoaded', function() {
    initParticles();
    // initNavigation(); // <-- Remove or comment out this line
    initScrollAnimations();
    initBackToTop();
    initKeyboardNavigation();
    initPerformanceMonitoring();
    initAccessibility();
    initErrorHandling();
    
  // New enhanced functions
  initContactForm();
  initEnhancedScrollAnimations();
  initFeatureCardInteractions();
  initStatisticsCounters();
  initEnhancedMobileNav();
  
  // New features
  initFAB();
  initSectionProgress();
  initTestimonialsCarousel();
  initEnhancedStatisticsCounters();
  // initEnhancedFeatureInteractions(); // Removed for clean appearance
  
  // CSS animations removed for clean appearance
});

// ===== Window Event Listeners ===== //
window.addEventListener('resize', debounce(() => {
  resizeCanvas();
}, 250));

window.addEventListener('beforeunload', () => {
  // Cleanup
  tvParticles = [];
  if (canvas && ctx) {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
  }
});

// ===== Export Functions for Global Access ===== //
window.TechyVia = {
  scrollToSection,
  showTestimonial,
  showNotification
};