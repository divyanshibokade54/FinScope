// Learning.js file for Youth Wealth Advisory Application

// Function to initialize the learning page
function initLearning() {
    // Initialize filter controls
    const levelFilter = document.getElementById('knowledge-level-filter');
    const typeFilter = document.getElementById('content-type-filter');
    const topicFilter = document.getElementById('topic-filter');
    const searchInput = document.getElementById('content-search');
    
    const filterHandler = () => filterLearningContent(levelFilter, typeFilter, topicFilter, searchInput);
    
    if (levelFilter) levelFilter.addEventListener('change', filterHandler);
    if (typeFilter) typeFilter.addEventListener('change', filterHandler);
    if (topicFilter) topicFilter.addEventListener('change', filterHandler);
    if (searchInput) {
        searchInput.addEventListener('input', filterHandler);
        // Clear search button
        const clearButton = document.getElementById('clear-search');
        if (clearButton) {
            clearButton.addEventListener('click', () => {
                searchInput.value = '';
                filterHandler();
            });
        }
    }
    
    // Initialize progress tracking
    initializeProgressTracking();
    
    // Initialize bookmark functionality
    initializeBookmarks();
    
    // Add card click handlers to expand content
    const contentCards = document.querySelectorAll('.learning-card');
    contentCards.forEach(card => {
        const expandButton = card.querySelector('.expand-content');
        const contentBody = card.querySelector('.content-body');
        
        if (expandButton && contentBody) {
            expandButton.addEventListener('click', function() {
                contentBody.classList.toggle('d-none');
                
                // Update button text
                const isExpanded = !contentBody.classList.contains('d-none');
                expandButton.innerHTML = isExpanded ? 
                    '<i class="fas fa-chevron-up"></i> Hide Content' : 
                    '<i class="fas fa-chevron-down"></i> Show Content';
                
                // If expanded, mark as started
                if (isExpanded) {
                    markContentAsStarted(card.getAttribute('data-id'));
                }
            });
        }
    });
}

// Function to filter learning content
function filterLearningContent(levelFilter, typeFilter, topicFilter, searchInput) {
    const contentCards = document.querySelectorAll('.learning-card');
    
    contentCards.forEach(card => {
        let visible = true;
        
        // Apply level filter
        if (levelFilter && levelFilter.value !== 'all') {
            const cardLevel = card.getAttribute('data-level');
            if (cardLevel !== levelFilter.value) {
                visible = false;
            }
        }
        
        // Apply type filter
        if (typeFilter && typeFilter.value !== 'all' && visible) {
            const cardType = card.getAttribute('data-type');
            if (cardType !== typeFilter.value) {
                visible = false;
            }
        }
        
        // Apply topic filter
        if (topicFilter && topicFilter.value !== 'all' && visible) {
            const cardTopic = card.getAttribute('data-topic');
            if (cardTopic !== topicFilter.value) {
                visible = false;
            }
        }
        
        // Apply search filter
        if (searchInput && searchInput.value.trim() !== '' && visible) {
            const searchTerm = searchInput.value.trim().toLowerCase();
            const cardTitle = card.querySelector('.card-title').textContent.toLowerCase();
            const cardDesc = card.querySelector('.card-text').textContent.toLowerCase();
            
            if (!cardTitle.includes(searchTerm) && !cardDesc.includes(searchTerm)) {
                visible = false;
            }
        }
        
        // Toggle visibility
        card.style.display = visible ? '' : 'none';
    });
    
    // Update count of displayed items
    updateFilteredCount(contentCards);
}

// Function to update the count of filtered items
function updateFilteredCount(contentCards) {
    const countElement = document.getElementById('filtered-count');
    if (!countElement) return;
    
    const totalCards = contentCards.length;
    const visibleCards = Array.from(contentCards).filter(card => 
        card.style.display !== 'none'
    ).length;
    
    countElement.textContent = `Showing ${visibleCards} of ${totalCards} resources`;
}

// Function to initialize progress tracking
function initializeProgressTracking() {
    // Load progress from localStorage
    const progress = getProgressData();
    
    // Update UI based on progress
    updateProgressUI(progress);
    
    // Initialize progress buttons
    const completeButtons = document.querySelectorAll('.mark-complete');
    completeButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            e.stopPropagation();
            
            const contentId = this.closest('.learning-card').getAttribute('data-id');
            toggleContentCompletion(contentId);
        });
    });
}

// Function to get progress data from localStorage
function getProgressData() {
    const progressData = localStorage.getItem('learningProgress');
    return progressData ? JSON.parse(progressData) : {
        started: [],
        completed: []
    };
}

// Function to save progress data to localStorage
function saveProgressData(progress) {
    localStorage.setItem('learningProgress', JSON.stringify(progress));
}

// Function to update UI based on progress data
function updateProgressUI(progress) {
    const contentCards = document.querySelectorAll('.learning-card');
    
    contentCards.forEach(card => {
        const contentId = card.getAttribute('data-id');
        const statusBadge = card.querySelector('.content-status');
        const completeButton = card.querySelector('.mark-complete');
        
        if (progress.completed.includes(contentId)) {
            // Mark as completed
            card.classList.add('border-success');
            if (statusBadge) {
                statusBadge.textContent = 'Completed';
                statusBadge.className = 'badge bg-success content-status';
            }
            if (completeButton) {
                completeButton.textContent = 'Mark as Incomplete';
                completeButton.className = 'btn btn-outline-success btn-sm mark-complete';
            }
        } else if (progress.started.includes(contentId)) {
            // Mark as in progress
            card.classList.add('border-warning');
            if (statusBadge) {
                statusBadge.textContent = 'In Progress';
                statusBadge.className = 'badge bg-warning content-status';
            }
            if (completeButton) {
                completeButton.textContent = 'Mark as Complete';
                completeButton.className = 'btn btn-outline-primary btn-sm mark-complete';
            }
        } else {
            // Not started
            card.classList.remove('border-success', 'border-warning');
            if (statusBadge) {
                statusBadge.textContent = 'Not Started';
                statusBadge.className = 'badge bg-secondary content-status';
            }
            if (completeButton) {
                completeButton.textContent = 'Mark as Complete';
                completeButton.className = 'btn btn-outline-primary btn-sm mark-complete';
            }
        }
    });
    
    // Update progress bar
    updateProgressBar(progress);
}

// Function to update the progress bar
function updateProgressBar(progress) {
    const progressBar = document.getElementById('learning-progress-bar');
    if (!progressBar) return;
    
    const contentCards = document.querySelectorAll('.learning-card');
    const totalContent = contentCards.length;
    
    if (totalContent === 0) return;
    
    const completedCount = progress.completed.length;
    const completionPercentage = Math.round((completedCount / totalContent) * 100);
    
    progressBar.style.width = `${completionPercentage}%`;
    progressBar.setAttribute('aria-valuenow', completionPercentage);
    progressBar.textContent = `${completionPercentage}%`;
    
    // Update progress text
    const progressText = document.getElementById('learning-progress-text');
    if (progressText) {
        progressText.textContent = `${completedCount} of ${totalContent} completed`;
    }
}

// Function to mark content as started
function markContentAsStarted(contentId) {
    const progress = getProgressData();
    
    // Check if already started or completed
    if (!progress.started.includes(contentId) && !progress.completed.includes(contentId)) {
        progress.started.push(contentId);
        saveProgressData(progress);
        updateProgressUI(progress);
    }
}

// Function to toggle content completion status
function toggleContentCompletion(contentId) {
    const progress = getProgressData();
    
    if (progress.completed.includes(contentId)) {
        // If already completed, mark as in progress
        progress.completed = progress.completed.filter(id => id !== contentId);
        if (!progress.started.includes(contentId)) {
            progress.started.push(contentId);
        }
    } else {
        // Mark as completed
        progress.completed.push(contentId);
        // Remove from started if present
        progress.started = progress.started.filter(id => id !== contentId);
    }
    
    saveProgressData(progress);
    updateProgressUI(progress);
}

// Function to initialize bookmarks
function initializeBookmarks() {
    // Load bookmarks from localStorage
    const bookmarks = getBookmarks();
    
    // Update UI based on bookmarks
    updateBookmarksUI(bookmarks);
    
    // Initialize bookmark buttons
    const bookmarkButtons = document.querySelectorAll('.bookmark-content');
    bookmarkButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            e.stopPropagation();
            
            const contentId = this.closest('.learning-card').getAttribute('data-id');
            toggleBookmark(contentId);
        });
    });
}

// Function to get bookmarks from localStorage
function getBookmarks() {
    const bookmarksData = localStorage.getItem('learningBookmarks');
    return bookmarksData ? JSON.parse(bookmarksData) : [];
}

// Function to save bookmarks to localStorage
function saveBookmarks(bookmarks) {
    localStorage.setItem('learningBookmarks', JSON.stringify(bookmarks));
}

// Function to update UI based on bookmarks
function updateBookmarksUI(bookmarks) {
    const contentCards = document.querySelectorAll('.learning-card');
    
    contentCards.forEach(card => {
        const contentId = card.getAttribute('data-id');
        const bookmarkButton = card.querySelector('.bookmark-content');
        
        if (bookmarkButton) {
            if (bookmarks.includes(contentId)) {
                bookmarkButton.innerHTML = '<i class="fas fa-bookmark"></i>';
                bookmarkButton.classList.add('text-warning');
                bookmarkButton.setAttribute('title', 'Remove Bookmark');
            } else {
                bookmarkButton.innerHTML = '<i class="far fa-bookmark"></i>';
                bookmarkButton.classList.remove('text-warning');
                bookmarkButton.setAttribute('title', 'Bookmark');
            }
        }
    });
}

// Function to toggle bookmark status
function toggleBookmark(contentId) {
    const bookmarks = getBookmarks();
    
    if (bookmarks.includes(contentId)) {
        // Remove bookmark
        const index = bookmarks.indexOf(contentId);
        bookmarks.splice(index, 1);
    } else {
        // Add bookmark
        bookmarks.push(contentId);
    }
    
    saveBookmarks(bookmarks);
    updateBookmarksUI(bookmarks);
}

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    // Initialize learning page if we're on that page
    if (document.querySelector('.learning-page')) {
        initLearning();
    }
});
