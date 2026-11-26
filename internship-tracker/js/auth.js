// ===== AUTHENTICATION MODULE =====

const AuthModule = {
  isLoggedIn() {
    return !!Storage.getCurrentUserId();
  },

  getCurrentUser() {
    const uid = Storage.getCurrentUserId();
    if (!uid) return null;
    return Storage.getUsers().find(u => u.id === uid) || null;
  },

  login(email, password) {
    if (!email || !password) return { error: 'Please fill in all fields.' };
    const user = Storage.getUserByEmail(email);
    if (!user) return { error: 'No account found with this email.' };
    if (user.password !== password) return { error: 'Incorrect password. Please try again.' };
    Storage.setSession(user.id);
    return { user };
  },

  signUp(name, email, password) {
    if (!name || !email || !password) return { error: 'Please fill in all fields.' };
    if (name.trim().length < 2) return { error: 'Name must be at least 2 characters.' };
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!emailRegex.test(email)) return { error: 'Please enter a valid email address.' };
    if (password.length < 6) return { error: 'Password must be at least 6 characters.' };
    const result = Storage.createUser(name.trim(), email.trim(), password);
    if (result.error) return result;
    Storage.setSession(result.user.id);
    return { user: result.user };
  },

  logout() {
    Storage.clearSession();
    showToast('Signed out successfully.', 'success');
    setTimeout(() => App.navigate('login'), 200);
  },
};
