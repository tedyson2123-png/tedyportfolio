'use strict';

(function () {
  const TYPED_PHRASES = ['Full-Stack Developer', 'Computer Engineering Student', 'Python & Flask Engineer', 'Backend & API Architect', 'UI/UX Problem Solver'];

  /* ── Typed Text Animation ─────────────────────────────────────────────── */
  (function initTyped() {
    const el = document.getElementById('typed-text');
    if (!el) return;
    let phraseIdx = 0;
    let charIdx = 0;
    let deleting = false;

    function tick() {
      const list = TYPED_PHRASES;
      const current = list[phraseIdx % list.length];
      if (deleting) {
        charIdx = Math.max(0, charIdx - 1);
      } else {
        charIdx = Math.min(current.length, charIdx + 1);
      }
      el.textContent = current.slice(0, charIdx);

      let delay = deleting ? 45 : 85;
      if (!deleting && charIdx === current.length) {
        delay = 1800;
        deleting = true;
      } else if (deleting && charIdx === 0) {
        deleting = false;
        phraseIdx = (phraseIdx + 1) % list.length;
        delay = 350;
      }
      setTimeout(tick, delay);
    }

    setTimeout(tick, 600);
  })();

  /* ── Scroll Reveal, Skill Bars & Back-to-Top ─────────────────────────── */
  (function initReveal() {
    // General reveal for other elements
    const revealTargets = document.querySelectorAll(
      '.project-card, .about-grid, .contact-grid, .about-facts .fact'
    );
    revealTargets.forEach(function (el) {
      el.classList.add('reveal');
    });

    if ('IntersectionObserver' in window) {
      const revealObserver = new IntersectionObserver(
        function (entries) {
          entries.forEach(function (entry) {
            if (entry.isIntersecting) {
              entry.target.classList.add('visible');
              revealObserver.unobserve(entry.target);
            }
          });
        },
        { threshold: 0.1 }
      );
      revealTargets.forEach(function (el) {
        revealObserver.observe(el);
      });

      // Skill bar animation
      const skillItems = document.querySelectorAll('.skill-bar-item');
      const skillObserver = new IntersectionObserver(
        function (entries) {
          entries.forEach(function (entry) {
            if (entry.isIntersecting) {
              entry.target.classList.add('visible');
              const fill = entry.target.querySelector('.skill-bar-fill');
              if (fill) {
                // Small delay so the slide-in transition starts first
                setTimeout(function () {
                  fill.classList.add('animate');
                }, 200);
              }
              skillObserver.unobserve(entry.target);
            }
          });
        },
        { threshold: 0.15 }
      );
      skillItems.forEach(function (el) {
        skillObserver.observe(el);
      });
    } else {
      // Fallback for browsers without IntersectionObserver
      revealTargets.forEach(function (el) {
        el.classList.add('visible');
      });
      document.querySelectorAll('.skill-bar-item').forEach(function (el) {
        el.classList.add('visible');
        const fill = el.querySelector('.skill-bar-fill');
        if (fill) fill.classList.add('animate');
      });
    }

    const backToTop = document.getElementById('back-to-top');
    if (backToTop) {
      window.addEventListener(
        'scroll',
        function () {
          backToTop.classList.toggle('visible', window.scrollY > 400);
        },
        { passive: true }
      );
    }
  })();

  /* ── Project Category Filtering ───────────────────────────────────────── */
  (function initProjectFilters() {
    const buttons = document.querySelectorAll('.filter-btn');
    const cards = document.querySelectorAll('.project-card');
    if (!buttons.length || !cards.length) return;

    buttons.forEach(function (btn) {
      btn.addEventListener('click', function () {
        const filter = btn.getAttribute('data-filter');
        buttons.forEach(function (b) {
          b.classList.remove('active');
        });
        btn.classList.add('active');

        cards.forEach(function (card) {
          const cats = (card.getAttribute('data-category') || '').split(' ');
          const show = filter === 'all' || cats.includes(filter);
          card.style.display = show ? 'flex' : 'none';
        });
      });
    });
  })();

  /* ── Project Case Study Modal ─────────────────────────────────────────── */
  (function initProjectModal() {
    const CASE_STUDIES = {
      hotel: {
        tag: 'Best Final Year Project · 2024',
        title: 'Hotel Management System',
        summary: 'End-to-end hospitality platform managing room inventory, reservations, guest stays, and billing workflows.',
        problem: 'Manual booking ledgers caused double-bookings, slow check-ins, and fragmented revenue reporting for staff.',
        arch: 'Server-rendered PHP MVC structure backed by normalized MySQL tables for rooms, guests, bookings, and invoices.',
        features: [
          'Real-time room availability checks preventing reservation conflicts',
          'Role-based admin dashboard for staff check-in/check-out operations',
          'Automated guest billing calculations and summary reporting',
          'Responsive booking management UI built with clean HTML5/CSS3',
        ],
        stack: ['PHP', 'MySQL', 'HTML5', 'CSS3'],
        repo: 'https://github.com/tedyson2123-png',
      },
      library: {
        tag: 'Management System',
        title: 'Library Management System',
        summary: 'Catalogue and circulation management system built to streamline book discovery, member lending, and returns.',
        problem: 'Tracking overdue books, active loans, and catalogue availability across hundreds of records was slow and error-prone.',
        arch: 'PHP & MySQL backend paired with interactive JavaScript search and dynamic filtering on the client side.',
        features: [
          'Instant book catalogue search and category filtering',
          'Member registration and borrowing history tracking',
          'Automated loan due-date and return status indicators',
          'Structured relational schema for authors, copies, and borrowers',
        ],
        stack: ['PHP', 'MySQL', 'JavaScript'],
        repo: 'https://github.com/tedyson2123-png',
      },
      inventory: {
        tag: 'Hackathon 1st Place · 2025',
        title: 'Real-Time Inventory Prototype',
        summary: '24-hour hackathon winning prototype delivering live stock monitoring, threshold alerts, transaction logs, and an AI chatbot for natural-language stock queries.',
        problem: 'Small warehouses lack affordable real-time visibility into low-stock items, rapid inbound/outbound changes, and an easy way for staff to query stock without learning complex dashboards.',
        arch: 'Node.js REST API powering a responsive dashboard with immediate stock state updates and alert queues. An integrated AI chatbot layer processes natural-language questions (e.g. "How many units of X are left?") and returns live answers by calling the inventory API internally.',
        features: [
          'Live stock level indicators with automatic low-threshold warnings',
          'Rapid inbound/outbound item adjustment workflow',
          'AI chatbot — staff type plain English questions and get instant stock answers',
          'Chatbot understands queries like "What items are running low?" and "Restock history for item Y"',
          'Audit trail of stock movements across team operators',
          'Built and pitched end-to-end in 24 hours by a team of three',
        ],
        stack: ['Node.js', 'REST API', 'JavaScript', 'AI Chatbot'],
        repo: 'https://github.com/tedyson2123-png',
      },
      portfolio: {
        tag: 'Full-Stack Web Platform · 2026',
        title: 'Full-Stack Portfolio & API',
        summary: 'Bilingual portfolio engineered for both Flask backend deployment and zero-dependency static hosting.',
        problem: 'Static portfolios lack backend contact persistence and secure asset endpoints, while pure backend sites break on static hosts.',
        arch: 'Progressive vanilla JS frontend communicating with a hardened Python Flask API (sanitized contact persistence + safe asset serving) with automatic static fallbacks.',
        features: [
          'Sanitized POST /api/contact endpoint with automatic mailto fallback',
          'English / Amharic (EN / አማ) instant UI language switcher',
          'Print-ready CV page (cv.html) plus automatic PDF detection',
          'Path-traversal-safe /files/ asset server and dynamic Share Hub',
        ],
        stack: ['Python', 'Flask', 'HTML5', 'CSS3', 'JavaScript'],
        repo: 'https://github.com/tedyson2123-png',
      },
      ltchms: {
        tag: 'Full-Stack · Java Spring Boot · 2025',
        title: 'LTCHMS — Local Tourism & Cultural Heritage Management System',
        summary: 'A full-stack web platform for cataloguing, managing, and discovering local tourism destinations and cultural heritage sites, built with Java Spring Boot and an interactive map interface.',
        problem: 'Local cultural and tourism sites in many regions lack a centralised digital presence, making it hard for visitors to discover them and for administrators to manage listings, media, and location data.',
        arch: 'Java 17 + Spring Boot 3.2 REST API with Spring Data JPA / Hibernate for the ORM layer and MySQL 8 for persistence. The frontend uses HTML5, CSS3, and vanilla JavaScript, with Leaflet.js + OpenStreetMap rendering an interactive map of all registered sites. Spring Security handles role-based form login for the admin dashboard.',
        features: [
          'Interactive Leaflet.js map showing all registered tourism and heritage sites with clickable markers',
          'Admin dashboard for creating, editing, and removing site listings with image uploads',
          'Role-based Spring Security — public browsing vs. authenticated admin operations',
          'Full CRUD REST API backed by Spring Data JPA / Hibernate and MySQL 8',
          'Site detail pages with description, location coordinates, images, and category tags',
          'Responsive HTML5/CSS3/JS frontend that works across desktop and mobile',
        ],
        stack: ['Java 17', 'Spring Boot 3.2', 'Spring Security', 'Spring Data JPA', 'Hibernate', 'MySQL 8', 'Leaflet.js', 'OpenStreetMap', 'HTML5', 'CSS3', 'JavaScript'],
        repo: 'https://github.com/tedyson2123-png',
      },
    };

    const modal = document.getElementById('project-modal');
    if (!modal) return;
    const closeBtn = document.getElementById('modal-close');
    const backdrop = document.getElementById('modal-backdrop');

    function openModal(key) {
      const data = CASE_STUDIES[key];
      if (!data) return;
      document.getElementById('modal-tag').textContent = data.tag;
      document.getElementById('modal-title').textContent = data.title;
      document.getElementById('modal-summary').textContent = data.summary;
      document.getElementById('modal-problem').textContent = data.problem;
      document.getElementById('modal-arch').textContent = data.arch;
      document.getElementById('modal-repo-link').href = data.repo;

      const featList = document.getElementById('modal-features');
      featList.textContent = '';
      data.features.forEach(function (item) {
        const li = document.createElement('li');
        li.textContent = item;
        featList.appendChild(li);
      });

      const stackWrap = document.getElementById('modal-stack');
      stackWrap.textContent = '';
      data.stack.forEach(function (tech) {
        const span = document.createElement('span');
        span.className = 'tag tag-sm';
        span.textContent = tech;
        stackWrap.appendChild(span);
      });

      modal.classList.remove('hidden');
      document.body.style.overflow = 'hidden';
    }

    function closeModal() {
      modal.classList.add('hidden');
      document.body.style.overflow = '';
    }

    document.querySelectorAll('.project-details-btn').forEach(function (btn) {
      btn.addEventListener('click', function () {
        openModal(btn.getAttribute('data-project'));
      });
    });

    if (closeBtn) closeBtn.addEventListener('click', closeModal);
    if (backdrop) backdrop.addEventListener('click', closeModal);
    document.addEventListener('keydown', function (ev) {
      if (ev.key === 'Escape' && !modal.classList.contains('hidden')) {
        closeModal();
      }
    });
  })();

  /* ── Smart CV Link (uses assets/cv.pdf if present, else cv.html) ──────── */
  (function initSmartCvLinks() {
    if (window.location.protocol === 'file:') return;
    // Always link to cv.html — view only, no download
    document.querySelectorAll('.cv-smart-link').forEach(function (link) {
      link.href = 'cv.html';
      link.removeAttribute('download');
    });
  })();

  /* ── Contact Form (Flask API with mailto fallback) + Copy Email ───────── */
  (function initContact() {
    const copyEmailBtn = document.getElementById('copy-email-btn');
    if (copyEmailBtn) {
      copyEmailBtn.addEventListener('click', function () {
        navigator.clipboard?.writeText('tedyson2123@gmail.com').then(function () {
          copyEmailBtn.textContent = 'Copied!';
          setTimeout(function () {
            copyEmailBtn.textContent = 'Copy';
          }, 2000);
        });
      });
    }

    const form = document.getElementById('contact-form');
    const submitBtn = document.getElementById('submit-btn');
    const btnText = document.getElementById('btn-text');
    const spinner = document.getElementById('btn-spinner');
    const statusBox = document.getElementById('form-status');
    if (!form) return;

    function setFieldError(id, msg) {
      const input = document.getElementById(id);
      const err = document.getElementById(id + '-error');
      if (input) input.classList.add('invalid');
      if (err) err.textContent = msg;
    }

    function clearFieldError(id) {
      const input = document.getElementById(id);
      const err = document.getElementById(id + '-error');
      if (input) input.classList.remove('invalid');
      if (err) err.textContent = '';
    }

    function isValidEmail(v) {
      return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v);
    }

    function showStatus(type, msg) {
      statusBox.textContent = msg;
      statusBox.className = 'form-status ' + type;
      statusBox.classList.remove('hidden');
      if (type === 'success') {
        setTimeout(function () {
          statusBox.classList.add('hidden');
        }, 6500);
      }
    }

    function setLoading(loading) {
      submitBtn.disabled = loading;
      if (spinner) spinner.classList.toggle('hidden', !loading);
      if (btnText) btnText.textContent = loading ? 'Sending…' : 'Send Message';
    }

    function openMailto(name, email, subject, message) {
      const body = encodeURIComponent('Name: ' + name + '\nEmail: ' + email + '\n\nMessage:\n' + message);
      const href = 'mailto:tedyson2123@gmail.com?subject=' + encodeURIComponent(subject) + '&body=' + body;
      window.location.href = href;
      showStatus('success', 'Your email client has opened with your message pre-filled. Please click Send to deliver it.');
      form.reset();
    }

    document.getElementById('name')?.addEventListener('blur', function (ev) {
      ev.target.value.trim().length >= 2
        ? clearFieldError('name')
        : setFieldError('name', 'Name must be at least 2 characters.');
    });
    document.getElementById('email')?.addEventListener('blur', function (ev) {
      const v = ev.target.value.trim();
      if (!v) setFieldError('email', 'Email is required.');
      else if (!isValidEmail(v)) setFieldError('email', 'Please enter a valid email address.');
      else clearFieldError('email');
    });
    document.getElementById('message')?.addEventListener('blur', function (ev) {
      ev.target.value.trim().length >= 10
        ? clearFieldError('message')
        : setFieldError('message', 'Message must be at least 10 characters.');
    });

    form.addEventListener('submit', async function (ev) {
      ev.preventDefault();
      ['name', 'email', 'message'].forEach(clearFieldError);
      statusBox.classList.add('hidden');

      const name = form.name.value.trim();
      const email = form.email.value.trim();
      const subject = form.subject?.value.trim() || 'Portfolio Contact';
      const message = form.message.value.trim();

      let valid = true;
      if (name.length < 2) {
        setFieldError('name', 'Name must be at least 2 characters.');
        valid = false;
      }
      if (!email) {
        setFieldError('email', 'Email is required.');
        valid = false;
      } else if (!isValidEmail(email)) {
        setFieldError('email', 'Please enter a valid email address.');
        valid = false;
      }
      if (message.length < 10) {
        setFieldError('message', 'Message must be at least 10 characters.');
        valid = false;
      }
      if (!valid) return;

      if (window.location.protocol === 'file:') {
        openMailto(name, email, subject, message);
        return;
      }

      setLoading(true);
      try {
        const res = await fetch('/api/contact', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ name: name, email: email, subject: subject, message: message }),
        });
        const contentType = res.headers.get('content-type') || '';
        if (!contentType.includes('application/json')) {
          openMailto(name, email, subject, message);
          return;
        }
        const data = await res.json();
        if (res.ok && data.success) {
          showStatus('success', data.message || 'Message received! I will get back to you soon.');
          form.reset();
        } else {
          const msg = Array.isArray(data.errors) ? data.errors.join(' ') : (data.message || 'Please check your inputs.');
          showStatus('error', msg);
        }
      } catch (_err) {
        openMailto(name, email, subject, message);
      } finally {
        setLoading(false);
      }
    });
  })();

  /* ── Documents & Resume Loader (Safe DOM construction + Static fallback) ─ */
  (function initDocuments() {
    const container = document.getElementById('docs-list');
    if (!container) return;

    function createDocCard(title, subtitle, href, btnLabel, icon, isDownload) {
      const card = document.createElement('div');
      card.className = 'doc-card';

      const ic = document.createElement('div');
      ic.className = 'doc-icon';
      ic.textContent = icon;

      const name = document.createElement('div');
      name.className = 'doc-name';
      name.textContent = title;

      const size = document.createElement('div');
      size.className = 'doc-size';
      size.textContent = subtitle;

      const link = document.createElement('a');
      link.className = 'doc-btn btn btn-outline';
      link.href = href;
      if (isDownload) {
        link.setAttribute('download', '');
      }
      link.textContent = btnLabel;

      card.appendChild(ic);
      card.appendChild(name);
      card.appendChild(size);
      card.appendChild(link);
      return card;
    }

    function renderFallbackResume() {
      container.className = 'docs-grid';
      container.textContent = '';
      container.appendChild(
        createDocCard(
          'Curriculum Vitae (Printable / PDF)',
          'Formatted ATS-ready Resume',
          'cv.html',
          'Open Resume',
          '📄',
          false
        )
      );
    }

    if (window.location.protocol === 'file:') {
      renderFallbackResume();
      return;
    }

    fetch('/api/files')
      .then(function (r) {
        const ct = r.headers.get('content-type') || '';
        if (!r.ok || !ct.includes('application/json')) {
          throw new Error('Static host');
        }
        return r.json();
      })
      .then(function (data) {
        container.className = 'docs-grid';
        container.textContent = '';
        container.appendChild(
          createDocCard(
            'Curriculum Vitae (Printable / PDF)',
            'Formatted ATS-ready Resume',
            'cv.html',
            'Open Resume',
            '📄',
            false
          )
        );
        if (data.success && Array.isArray(data.files)) {
          data.files.forEach(function (f) {
            // Skip all image files — only show PDFs
            const isPdf = f.type === 'pdf';
            if (!isPdf) return;
            const rel = encodeURI(String(f.path || '').replace(/^assets\//, ''));
            container.appendChild(
              createDocCard(
                String(f.name || 'Document'),
                String(f.size_kb || 0) + ' KB',
                '/files/' + rel,
                'View',
                '📑',
                false  // no download attribute — view only
              )
            );
          });
        }
      })
      .catch(function () {
        renderFallbackResume();
      });
  })();

})();