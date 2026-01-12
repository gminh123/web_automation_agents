// Scroll to section
function scrollToSection(sectionId) {
    const section = document.getElementById(sectionId);
    if (section) {
        section.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
}

// Show about modal
function showAbout() {
    const modal = document.getElementById('aboutModal');
    if (modal) {
        modal.classList.add('show');
    }
}

// Close about modal
function closeAbout() {
    const modal = document.getElementById('aboutModal');
    if (modal) {
        modal.classList.remove('show');
    }
}

// Close modal when clicking outside
window.onclick = function(event) {
    const modal = document.getElementById('aboutModal');
    if (event.target === modal) {
        modal.classList.remove('show');
    }
}

document.addEventListener("DOMContentLoaded", () => {
    // Auto-scroll to results
    const resultBlocks = document.querySelectorAll(".result-block, .export-block");
    if (resultBlocks.length > 0) {
        resultBlocks[0].scrollIntoView({ behavior: "smooth", block: "start" });
    }

    // Form submission handling
    const searchForm = document.getElementById('searchForm');
    if (searchForm) {
        searchForm.addEventListener('submit', (e) => {
            const query = document.getElementById('query').value.trim();
            if (!query) {
                e.preventDefault();
                alert('Vui lòng nhập chủ đề cần tìm hiểu');
                return;
            }
            
            // Disable button during submission
            const btn = e.target.querySelector('button[type="submit"]');
            btn.disabled = true;
            btn.innerHTML = '⏳ Đang phân tích...';
        });
    }

    // Copy to clipboard functionality
    const codeBlocks = document.querySelectorAll('.markdown pre');
    codeBlocks.forEach(block => {
        block.style.position = 'relative';
        const copyBtn = document.createElement('button');
        copyBtn.textContent = '📋 Copy';
        copyBtn.style.cssText = `
            position: absolute;
            top: 10px;
            right: 10px;
            padding: 6px 12px;
            background: #667eea;
            color: white;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            font-size: 12px;
            font-weight: 600;
            transition: all 0.3s ease;
        `;
        copyBtn.onmouseover = () => copyBtn.style.background = '#764ba2';
        copyBtn.onmouseout = () => copyBtn.style.background = '#667eea';
        copyBtn.onclick = (e) => {
            e.preventDefault();
            const text = block.textContent;
            navigator.clipboard.writeText(text).then(() => {
                copyBtn.textContent = '✅ Đã copy';
                copyBtn.style.background = '#28a745';
                setTimeout(() => {
                    copyBtn.textContent = '📋 Copy';
                    copyBtn.style.background = '#667eea';
                }, 2000);
            }).catch(() => {
                alert('Không thể sao chép');
            });
        };
        block.appendChild(copyBtn);
    });

    // Navigation menu active state
    const navLinks = document.querySelectorAll('.nav-menu a');
    navLinks.forEach(link => {
        link.addEventListener('click', (e) => {
            if (link.getAttribute('href') === '#') {
                e.preventDefault();
            }
            navLinks.forEach(l => l.classList.remove('active'));
            link.classList.add('active');
        });
    });

    // Smooth scroll for all internal links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            const href = this.getAttribute('href');
            if (href !== '#') {
                e.preventDefault();
                const target = document.querySelector(href);
                if (target) {
                    target.scrollIntoView({ behavior: 'smooth', block: 'start' });
                }
            }
        });
    });

    // Add loading animation to button
    const submitBtn = document.getElementById('searchBtn');
    if (submitBtn) {
        submitBtn.addEventListener('click', function() {
            if (!this.disabled) {
                this.innerHTML = '⏳ Đang phân tích...';
            }
        });
    }

    // Set first nav link as active by default
    if (navLinks.length > 0) {
        navLinks[0].classList.add('active');
    }
});
