const API_BASE_URL = 'http://localhost:8000/api';

async function handleResponse(response) {
    if (!response.ok) {
        const errorText = await response.text();
        let errorData;
        try {
            errorData = JSON.parse(errorText);
        } catch (e) {
            errorData = { detail: errorText };
        }
        
        console.error('API Error Details:', {
            status: response.status,
            statusText: response.statusText,
            errorData: errorData,
            url: response.url,
            headers: Object.fromEntries(response.headers.entries())
        });

        
        if (typeof errorData === 'object' && errorData !== null) {
            const errorMessages = Object.entries(errorData)
                .map(([field, errors]) => {
                    const errorText = Array.isArray(errors) ? errors.join(', ') : errors;
                    return `${field}: ${errorText}`;
                })
                .join('\n');
            throw new Error(errorMessages || 'Something went wrong');
        }
        
        throw new Error(errorData.detail || errorData.message || 'Something went wrong');
    }
    return response.json();
}

const auth = {
    async register(userData) {
        try {
            console.log('Starting registration process...');
            console.log('Frontend origin:', window.location.origin);
            console.log('Frontend protocol:', window.location.protocol);
            console.log('Frontend host:', window.location.host);
            
           
            try {
                console.log('Testing network connectivity...');
                const testResponse = await fetch('http://localhost:8000/', {
                    method: 'HEAD',
                    mode: 'no-cors' 
                });
                console.log('Network test completed');
            } catch (networkError) {
                console.error('Network test failed:', networkError);
                throw new Error('Cannot connect to the server. Please check if the server is running at http://localhost:8000');
            }

            console.log('Attempting registration with data:', { ...userData, password: '[REDACTED]', password2: '[REDACTED]' });
            
            const registrationUrl = 'http://localhost:8000/api/auth/register/';
            console.log('Registration URL:', registrationUrl);
            
            const response = await fetch(registrationUrl, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Accept': 'application/json',
                },
                body: JSON.stringify(userData),
                mode: 'cors', 
            }).catch(error => {
                console.error('Fetch error details:', {
                    name: error.name,
                    message: error.message,
                    stack: error.stack
                });
                throw error;
            });
            
            console.log('Registration response status:', response.status);
            console.log('Registration response headers:', Object.fromEntries(response.headers.entries()));
            
            const responseText = await response.text();
            console.log('Registration response text:', responseText);
            
            let data;
            try {
                data = JSON.parse(responseText);
                console.log('Registration response data:', data);
            } catch (parseError) {
                console.error('Failed to parse response as JSON:', parseError);
                throw new Error('Server returned invalid response format');
            }
            
            if (!response.ok) {
                
                if (response.status === 400 && data) {
                    const errorMessages = Object.entries(data)
                        .map(([field, errors]) => `${field}: ${Array.isArray(errors) ? errors.join(', ') : errors}`)
                        .join('\n');
                    throw new Error(errorMessages || 'Registration failed');
                }
                throw new Error(data.message || data.detail || 'Registration failed');
            }
            
            console.log('Registration successful:', data);
            return data;
        } catch (error) {
            console.error('Registration error:', {
                name: error.name,
                message: error.message,
                stack: error.stack
            });
            
            if (error.name === 'TypeError' && error.message === 'Failed to fetch') {
                if (window.location.protocol === 'file:') {
                    throw new Error('Cannot connect to the server. You are opening the page directly from your filesystem. Please serve the frontend files through a web server.');
                }
                throw new Error('Cannot connect to the server. Please check if the server is running at http://localhost:8000');
            }
            throw error;
        }
    },

    // Login user
    async login(credentials) {
        console.log('=== Starting Login Process ===');
        const formData = new URLSearchParams();
        formData.append('username', credentials.username);
        formData.append('password', credentials.password);

        try {
            console.log('Sending login request to server...');
            const response = await fetch('http://localhost:8000/api/auth/token/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/x-www-form-urlencoded',
                    'Accept': 'application/json',
                },
                body: formData,
            });
            
            console.log('Login response status:', response.status);
            const data = await handleResponse(response);
            console.log('Full login response data:', JSON.stringify(data, null, 2));

            if (!data.token) {
                console.error('No token in response data');
                throw new Error('No token received from server');
            }

            // Log Token
            console.log('Received token:', data.token);
            console.log('Token type:', typeof data.token);
            console.log('Token length:', data.token.length);

            localStorage.setItem('token', data.token);
            console.log('Token stored in localStorage');
            
            console.log('Updating navigation after login...');
            await this.updateNavigation();
            
            console.log('=== Login Process Complete ===');
            return data;
        } catch (error) {
            console.error('Login error:', error);
            localStorage.removeItem('token');
            throw error;
        }
    },

    // Logout user
    logout() {
        console.log('Logging out...');
        localStorage.removeItem('token');
        console.log('Token removed from localStorage');
        window.location.href = '/login.html';
    },

    isLoggedIn() {
        try {
            const token = localStorage.getItem('token');
            if (!token) {
                console.log('No token found in localStorage');
                return false;
            }

            console.log('Checking token:', token);
            console.log('Token type:', typeof token);
            console.log('Token length:', token.length);

            return true;
        } catch (error) {
            console.error('Error checking token:', error);
            localStorage.removeItem('token');
            return false;
        }
    },

    async getCurrentUser() {
        const token = localStorage.getItem('token');
        if (!token) {
            console.log('No token available for getCurrentUser');
            return null;
        }

        try {
            console.log('Fetching current user info...');
            const response = await fetch(`${API_BASE_URL}/users/me/`, {
                headers: {
                    'Authorization': `Token ${token}`,
                    'Accept': 'application/json',
                },
            });
            
            console.log('User info response status:', response.status);
            
            if (!response.ok) {
                if (response.status === 401) {
                    console.log('Token is invalid, clearing it');
                    localStorage.removeItem('token');
                    return null;
                }
                throw new Error('Failed to get user info');
            }
            
            const userData = await response.json();
            console.log('Successfully got user info:', userData);
            return userData;
        } catch (error) {
            console.error('Error getting user info:', error);
            localStorage.removeItem('token');
            return null;
        }
    },

    // Update user profile
    async updateProfile(userData) {
        const token = localStorage.getItem('token');
        if (!token) throw new Error('Not authenticated');

        const response = await fetch(`${API_BASE_URL}/users/me/`, {
            method: 'PATCH',
            headers: {
                'Authorization': `Token ${token}`,
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(userData),
        });
        return handleResponse(response);
    },

    // Change password
    async changePassword(passwordData) {
        const token = localStorage.getItem('token');
        if (!token) throw new Error('Not authenticated');

        const response = await fetch(`${API_BASE_URL}/users/change-password/`, {
            method: 'POST',
            headers: {
                'Authorization': `Token ${token}`,
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(passwordData),
        });
        return handleResponse(response);
    },

    async updateNavigation() {
        console.log('=== Starting Navigation Update ===');
        
        const loginLink = document.getElementById('login-link');
        const profileContainer = document.getElementById('profile-button-container');
        
        console.log('Login link found:', !!loginLink);
        console.log('Profile container found:', !!profileContainer);
        
        if (!loginLink || !profileContainer) {
            console.error('Required navigation elements not found');
            return;
        }

        const token = localStorage.getItem('token');
        console.log('Token in localStorage:', !!token);
        
        const isLoggedIn = this.isLoggedIn();
        console.log('Is logged in:', isLoggedIn);

        if (isLoggedIn) {
            // User is logged in
            console.log('User is logged in, updating navigation...');
            
            // Hide login button
            loginLink.parentElement.style.display = 'none';
            console.log('Login button hidden');
            
            // Get user info
            try {
                const user = await this.getCurrentUser();
                console.log('Current user info:', user);

                if (user) {
                    console.log('Creating profile button...');
                    // Create profile button
                    profileContainer.innerHTML = `
                        <div class="profile-button">
                            <a href="#" class="profile-trigger" id="profile-trigger">
                                <i class="fas fa-user-circle"></i>
                                <span id="nav-unread-count" class="nav-unread-badge" style="display: none;"></span>
                            </a>
                            <div class="profile-dropdown" id="profile-dropdown">
                                <div class="user-info">
                                    <div class="user-avatar">
                                        <i class="fas fa-user-circle"></i>
                                    </div>
                                    <div class="user-details">
                                        <span class="username">${user.username}</span>
                                        <span class="user-email">${user.email}</span>
                                    </div>
                                </div>
                                <div class="dropdown-divider"></div>
                                <a href="messages.html" class="messages-link">
                                    <i class="fas fa-envelope"></i> Messages
                                    <span id="dropdown-unread-count" class="unread-badge" style="display: none;"></span>
                                </a>
                                <a href="user_profile.html"><i class="fas fa-user"></i> Manage Profile</a>
                                <a href="my_books.html"><i class="fas fa-book"></i> My Books</a>
                                <a href="settings.html"><i class="fas fa-cog"></i> Settings</a>
                                <div class="dropdown-divider"></div>
                                <a href="#" id="logout-link"><i class="fas fa-sign-out-alt"></i> Logout</a>
                            </div>
                        </div>
                    `;
                    console.log('Profile button HTML added to container');

                 
                    const profileTrigger = document.getElementById('profile-trigger');
                    const profileDropdown = document.getElementById('profile-dropdown');
                    if (profileTrigger && profileDropdown) {
                        profileTrigger.addEventListener('click', function(e) {
                            e.preventDefault();
                            profileDropdown.classList.toggle('open');
                        });
                        
                        document.addEventListener('click', function(event) {
                            if (!profileContainer.contains(event.target)) {
                                profileDropdown.classList.remove('open');
                            }
                        });
                       
                        profileDropdown.querySelectorAll('a').forEach(item => {
                            item.addEventListener('click', function() {
                                profileDropdown.classList.remove('open');
                            });
                        });
                    }

                 
                    const logoutLink = profileContainer.querySelector('#logout-link');
                    if (logoutLink) {
                        logoutLink.addEventListener('click', (e) => {
                            e.preventDefault();
                            this.logout();
                        });
                        console.log('Logout handler added');
                    }

                
                    const updateUnreadCount = async () => {
                        try {
                            const messages = await this.messages.getInbox();
                            const unreadCount = messages.filter(msg => !msg.is_read).length;
                            
                            const navBadge = document.getElementById('nav-unread-count');
                            const dropdownBadge = document.getElementById('dropdown-unread-count');
                            
                            if (unreadCount > 0) {
                                navBadge.textContent = unreadCount;
                                dropdownBadge.textContent = unreadCount;
                                navBadge.style.display = 'inline';
                                dropdownBadge.style.display = 'inline';
                            } else {
                                navBadge.style.display = 'none';
                                dropdownBadge.style.display = 'none';
                            }
                        } catch (error) {
                            console.error('Error updating unread count:', error);
                        }
                    };

                  
                    updateUnreadCount();

                    setInterval(updateUnreadCount, 30000);
                } else {
                    console.error('Failed to get user info');
                }
            } catch (error) {
                console.error('Error getting user info:', error);
            }
        } else {

            console.log('User is not logged in, showing login button and hiding profile');

            loginLink.parentElement.style.display = 'inline-block';
            console.log('Login button shown');
            

            profileContainer.innerHTML = '';
            console.log('Profile container cleared');
        }
        console.log('=== Navigation Update Complete ===');
    },
};

const style = document.createElement('style');
style.textContent = `
    .profile-button {
        position: relative;
    }
    .profile-trigger {
        display: flex;
        align-items: center;
        padding: 8px;
        color: #333;
        text-decoration: none;
        cursor: pointer;
        border-radius: 50%;
        transition: background-color 0.2s;
    }
    .profile-trigger:hover, .profile-trigger.active {
        background-color: rgba(0, 0, 0, 0.05);
    }
    .profile-trigger i {
        font-size: 24px;
        color: #007bff;
    }
    .profile-dropdown {
        display: none;
        position: absolute;
        right: 0;
        top: 100%;
        background: white;
        border: 1px solid #ddd;
        border-radius: 8px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
        min-width: 250px;
        z-index: 1000;
        margin-top: 10px;
    }
    .profile-dropdown.open {
        display: block;
    }
    .user-info {
        padding: 15px;
        background-color: #f8f9fa;
        border-radius: 8px 8px 0 0;
        display: flex;
        align-items: center;
        gap: 12px;
    }
    .user-avatar {
        font-size: 40px;
        color: #007bff;
    }
    .user-details {
        display: flex;
        flex-direction: column;
    }
    .username {
        font-weight: bold;
        color: #333;
    }
    .user-email {
        font-size: 0.9em;
        color: #666;
    }
    .dropdown-divider {
        height: 1px;
        background-color: #eee;
        margin: 5px 0;
    }
    .profile-dropdown a {
        display: flex;
        align-items: center;
        gap: 10px;
        padding: 12px 15px;
        color: #333;
        text-decoration: none;
        transition: background-color 0.2s;
    }
    .profile-dropdown a:hover {
        background-color: #f8f9fa;
        color: #007bff;
    }
    .profile-dropdown a i {
        width: 20px;
        text-align: center;
    }
    @media (max-width: 768px) {
        .profile-dropdown {
            position: fixed;
            top: 60px;
            right: 10px;
            left: 10px;
            width: auto;
        }
    }
`;
document.head.appendChild(style);

// Books API calls
const books = {
    // Get all books
    async getAll(filters = {}) {
        const queryString = new URLSearchParams(filters).toString();
        const response = await fetch(`${API_BASE_URL}/books/${queryString ? `?${queryString}` : ''}`);
        return handleResponse(response);
    },

    // Get popular books
    async getPopular(limit = 3) {
        const response = await fetch(`${API_BASE_URL}/books/?sort_by=popularity&limit=${limit}`);
        return handleResponse(response);
    },

    // Get a single book by ID
    async getById(id) {
        const response = await fetch(`${API_BASE_URL}/books/${id}/`);
        return handleResponse(response);
    },

    // Create a new book listing
    async create(bookData) {
        const token = localStorage.getItem('token');
        if (!token) throw new Error('Not authenticated');

        console.log('Creating book with data:', {
            ...bookData,
            cover_image: bookData.cover_image ? `File: ${bookData.cover_image.name}` : null
        });

        const formData = new FormData();
        
        // Append all book data to formData
        Object.keys(bookData).forEach(key => {
            if (key === 'cover_image' && bookData[key] instanceof File) {
                formData.append(key, bookData[key]);
                console.log(`Appending file: ${key}:`, bookData[key].name);
            } else if (key === 'category_id') {
                formData.append('category_id', bookData[key]);
                console.log(`Appending category_id: ${bookData[key]}`);
            } else if ((key === 'price' || key === 'publication_year') && bookData[key] === '') {
                // Skip empty price 
                console.log(`Skipping empty field: ${key}`);
            } else if (bookData[key] !== null && bookData[key] !== undefined && bookData[key] !== '') {
                formData.append(key, bookData[key]);
                console.log(`Appending: ${key}:`, bookData[key]);
            }
        });

        console.log('FormData contents:');
        for (let pair of formData.entries()) {
            console.log(pair[0] + ': ' + pair[1]);
        }

        console.log('Sending request to:', `${API_BASE_URL}/books/`);
        console.log('With token:', token);

        const response = await fetch(`${API_BASE_URL}/books/`, {
            method: 'POST',
            headers: {
                'Authorization': `Token ${token}`,
            },
            body: formData
        });

        // Log response details 
        console.log('Response status:', response.status);
        console.log('Response headers:', Object.fromEntries(response.headers.entries()));

        return handleResponse(response);
    },

    // Update a book listing
    async update(id, bookData) {
        const token = localStorage.getItem('token');
        if (!token) throw new Error('Not authenticated');

        const formData = new FormData();
        Object.keys(bookData).forEach(key => {
            if (key === 'cover_image' && bookData[key] instanceof File) {
                formData.append(key, bookData[key]);
            } else {
                formData.append(key, bookData[key]);
            }
        });

        const response = await fetch(`${API_BASE_URL}/books/${id}/`, {
            method: 'PATCH',
            headers: {
                'Authorization': `Token ${token}`,
            },
            body: formData,
        });
        return handleResponse(response);
    },

    // Delete a book listing
    async delete(id) {
        const token = localStorage.getItem('token');
        if (!token) throw new Error('Not authenticated');

        const response = await fetch(`${API_BASE_URL}/books/${id}/`, {
            method: 'DELETE',
            headers: {
                'Authorization': `Token ${token}`,
            },
        });
        if (response.status === 204) return true;
        return handleResponse(response);
    },

    // Get all categories
    async getCategories() {
        const response = await fetch(`${API_BASE_URL}/categories/`);
        return handleResponse(response);
    },
};

// Messages API
const messages = {
    // Send a message to another user
    async send(messageData) {
        const token = localStorage.getItem('token');
        if (!token) throw new Error('Not authenticated');

        const response = await fetch(`${API_BASE_URL}/messages/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Token ${token}`,
            },
            body: JSON.stringify({
                recipient_username: messageData.recipient_username,
                content: messageData.content,
            }),
        });
        return handleResponse(response);
    },

    // Get all messages for the current user
    async getInbox() {
        const token = localStorage.getItem('token');
        if (!token) throw new Error('Not authenticated');

        const response = await fetch(`${API_BASE_URL}/messages/inbox/`, {
            headers: {
                'Authorization': `Token ${token}`,
            },
        });
        const data = await handleResponse(response);
        return data || [];
    },

    // Get sent messages
    async getSent() {
        const token = localStorage.getItem('token');
        if (!token) throw new Error('Not authenticated');

        const response = await fetch(`${API_BASE_URL}/messages/sent/`, {
            headers: {
                'Authorization': `Token ${token}`,
            },
        });
        const data = await handleResponse(response);
        return data || [];
    },

    async markAsRead(messageId) {
        const token = localStorage.getItem('token');
        if (!token) throw new Error('Not authenticated');

        const response = await fetch(`${API_BASE_URL}/messages/${messageId}/read/`, {
            method: 'POST',
            headers: {
                'Authorization': `Token ${token}`,
            },
        });
        return handleResponse(response);
    },

    async getUnreadCount() {
        const token = localStorage.getItem('token');
        if (!token) return 0;

        try {
            const messages = await this.getInbox();
            return messages.filter(msg => !msg.is_read).length;
        } catch (error) {
            console.error('Error getting unread count:', error);
            return 0;
        }
    }
};

// Wishlist API
const wishlist = {
    // Get user's wishlist
    async getAll() {
        const token = localStorage.getItem('token');
        if (!token) throw new Error('Not authenticated');

        const response = await fetch(`${API_BASE_URL}/wishlist/`, {
            headers: {
                'Authorization': `Token ${token}`,
            },
        });
        return handleResponse(response);
    },

    // Toggle book in wishlist (add/remove)
    async toggle(bookId) {
        const token = localStorage.getItem('token');
        if (!token) throw new Error('Not authenticated');

        const response = await fetch(`${API_BASE_URL}/wishlist/toggle/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Token ${token}`,
            },
            body: JSON.stringify({ book_id: bookId }),
        });
        return handleResponse(response);
    },

    // Check if a book is in user's wishlist
    async isInWishlist(bookId) {
        const token = localStorage.getItem('token');
        if (!token) return false;

        try {
            const wishlist = await this.getAll();
            return wishlist.some(item => item.book.id === bookId);
        } catch (error) {
            console.error('Error checking wishlist:', error);
            return false;
        }
    }
};

// Export the API functions
window.api = {
    auth,
    books,
    messages,
    wishlist
}; 