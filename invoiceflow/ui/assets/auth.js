export default function({parentElement, data, setTriggerValue}) {
  const root = parentElement.querySelector('.invoiceflow-auth');
  if (!root) return;
  const q = (selector) => root.querySelector(selector);
  const form = q('#if-auth-form');
  const email = q('#if-email');
  const password = q('#if-password');
  const confirm = q('#if-confirm');
  const emailField = q('#if-email-field');
  const passwordField = q('#if-password-field');
  const confirmField = q('#if-confirm-field');
  const forgot = q('#if-forgot');
  const or = q('#if-or');
  const google = q('#if-google');
  const signupCaption = q('#if-switch-caption');
  const toggle = q('#if-switch');
  const button = q('#if-submit');
  const notice = q('#if-auth-notice');
  const formWrapper = q('#if-auth-fields-wrapper');
  const success = q('#if-auth-success');

  if (data && data.redirect_url) {
    const authLink = document.createElement('a');

    authLink.href = data.redirect_url;
    authLink.target = '_top';
    authLink.rel = 'noopener noreferrer';
    authLink.textContent = 'Open Google sign-in';

    authLink.style.cssText = [
      'display:flex',
      'align-items:center',
      'justify-content:center',
      'width:100%',
      'min-height:54px',
      'background:#087f5b',
      'color:white',
      'border-radius:12px',
      'text-decoration:none',
      'font-size:16px',
      'font-weight:700'
    ].join(';');

    google.replaceWith(authLink);

    notice.hidden = false;
    notice.textContent = 'Click Open Google sign-in to continue.';
    notice.classList.add('ok');
    return;
  }

  const isLoggedIn = Boolean(data?.logged_in) && !Boolean(data?.reset_mode);
  formWrapper.hidden = isLoggedIn;
  success.hidden = !isLoggedIn;
  if (isLoggedIn) {
    q('#if-user-email').textContent = data.user_email || '';
    q('#if-logout').onclick = () => setTriggerValue('action', {kind: 'logout'});
  }

  const msg = data?.message || '';
  notice.hidden = !msg;
  notice.textContent = msg;
  notice.classList.toggle('ok', data?.message_type === 'ok');
  let view = data?.reset_mode ? 'reset_update' : (data?.view || 'signin');

  const title = q('.auth-form h1');
  const subtitle = q('.auth-form .subtitle');
  const titleMap = {
    signin: ['Welcome back', 'Sign in to your workspace.'],
    signup: ['Create account', 'Join InvoiceFlow Pro today.'],
    reset_request: ['Reset password', 'We will email you a recovery link.'],
    reset_update: ['New password', 'Choose a secure password for your account.']
  };
  const buttonMap = {
    signin: 'Sign in  →', signup: 'Create account  →',
    reset_request: 'Send reset link  →', reset_update: 'Update password  →'
  };
  function changeView(next) {
    view = next;
    const [heading, subheading] = titleMap[view] || titleMap.signin;
    title.textContent = heading;
    subtitle.textContent = subheading;
    button.textContent = buttonMap[view] || buttonMap.signin;
    const isSignup = view === 'signup';
    const isResetUpdate = view === 'reset_update';
    const isResetRequest = view === 'reset_request';
    const isSignIn = view === 'signin';
    emailField.hidden = isResetUpdate;
    passwordField.hidden = isResetRequest;
    confirmField.hidden = !(isSignup || isResetUpdate);
    email.required = !isResetUpdate;
    password.required = !isResetRequest;
    confirm.required = isSignup || isResetUpdate;
    forgot.hidden = !isSignIn;
    or.hidden = !(isSignIn || isSignup);
    google.hidden = !(isSignIn || isSignup);
    signupCaption.hidden = isResetUpdate;
    if (isSignIn) {
      signupCaption.firstChild.textContent = 'New to InvoiceFlow? ';
      toggle.textContent = 'Create an account';
    } else if (isSignup || isResetRequest) {
      signupCaption.firstChild.textContent = 'Already have an account? ';
      toggle.textContent = 'Sign in';
    }
    password.autocomplete = (isSignIn ? 'current-password' : 'new-password');
    password.minLength = isSignIn ? 1 : 8;
  }
  changeView(view);

  toggle.onclick = () => {changeView(view === 'signin' ? 'signup' : 'signin');password.value='';confirm.value='';notice.hidden=true;};
  forgot.onclick = () => {changeView('reset_request');password.value='';confirm.value='';notice.hidden=true;};
  q('#if-toggle-password').onclick = () => {
    password.type = password.type === 'password' ? 'text' : 'password';
    q('#if-toggle-password').setAttribute('aria-label', password.type === 'password' ? 'Show password' : 'Hide password');
  };
  google.onclick = () => setTriggerValue('action', {kind:'google'});
  form.onsubmit = (event) => {
    event.preventDefault();
    if (!form.reportValidity()) return;
    const accountEmail = email.value.trim();
    const accountPassword = password.value;
    const verify = confirm.value;
    if ((view === 'signup' || view === 'reset_update') && accountPassword !== verify) {
      notice.hidden = false;
      notice.classList.remove('ok');
      notice.textContent = 'The passwords do not match.';
      return;
    }
    const kind = view;
    const payload = {kind, email:accountEmail, password:accountPassword};
    setTriggerValue('action', payload);
    password.value = '';
    confirm.value = '';
  };
}
