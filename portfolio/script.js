// Smooth scroll
document.querySelectorAll('a[href^="#"]').forEach(link => {
  link.addEventListener('click', function (e) {
    const target = document.querySelector(this.getAttribute('href'));
    if (!target) return;
    e.preventDefault();
    target.scrollIntoView({ behavior: 'smooth', block: 'start' });
  });
});

// Mobile nav toggle
const navToggle = document.querySelector('.nav-toggle');
const mainNav = document.querySelector('.main-nav');
if (navToggle && mainNav) {
  navToggle.addEventListener('click', () => {
    mainNav.classList.toggle('show');
  });
}

// Scroll spy for active nav links
const sections = document.querySelectorAll('section');
const navLinks = document.querySelectorAll('.nav-link');
window.addEventListener('scroll', () => {
  let current = '';
  sections.forEach(section => {
    const sectionTop = section.offsetTop - 80;
    if (pageYOffset >= sectionTop) {
      current = section.getAttribute('id');
    }
  });
  navLinks.forEach(link => link.classList.remove('active'));
  document.querySelectorAll(`.main-nav a[href="#${current}"]`).forEach(link => link.classList.add('active'));
});

// Contact form submit
const contactForm = document.getElementById('contactForm');
const formMessage = document.getElementById('formMessage');

contactForm.addEventListener('submit', function(e) {
  e.preventDefault();
  const name = contactForm.name.value.trim();
  const email = contactForm.email.value.trim();
  const message = contactForm.message.value.trim();
  if(name && email && message){
    formMessage.textContent = "Thank you! Your message has been sent.";
    formMessage.style.color = "green";
    contactForm.reset();
  } else {
    formMessage.textContent = "Please fill out all fields.";
    formMessage.style.color = "red";
  }
});

// Animate skill bars on scroll
function animateSkillBars() {
  document.querySelectorAll('.skill-bar-fill').forEach(bar => {
    const width = bar.getAttribute('style').match(/width:\s*(\d+)%/);
    if (width && bar.offsetParent !== null) {
      bar.style.width = width[1] + '%';
    }
  });
}
window.addEventListener('DOMContentLoaded', animateSkillBars);
window.addEventListener('scroll', animateSkillBars);

// 3D Tilt effect for cards and device (less vibration)
function tiltEffect() {
  document.querySelectorAll('.tilt').forEach(card => {
    card.addEventListener('mousemove', function(e) {
      const rect = card.getBoundingClientRect();
      const x = e.clientX - rect.left - rect.width/2;
      const y = e.clientY - rect.top - rect.height/2;
      card.style.transform = `rotateY(${x/40}deg) rotateX(${-y/40}deg) scale(1.03)`;
    });
    card.addEventListener('mouseleave', function() {
      card.style.transform = '';
    });
  });
}
window.addEventListener('DOMContentLoaded', tiltEffect);

// Section fade-in on scroll
function revealOnScroll() {
  document.querySelectorAll('.fade-in').forEach(section => {
    const rect = section.getBoundingClientRect();
    if(rect.top < window.innerHeight - 80) {
      section.style.animationPlayState = 'running';
    }
  });
}
window.addEventListener('scroll', revealOnScroll);
window.addEventListener('DOMContentLoaded', revealOnScroll);
