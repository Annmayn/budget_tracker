import { useState } from 'react'
import LogInScreen from './LogInScreen.tsx'
import SignUpScreen from './SignUpScreen.tsx'

type AuthScreensProps = {
  onLoggedIn: () => void
}

/** What a visitor who is not logged in sees: log in, or sign up. */
function AuthScreens({ onLoggedIn }: AuthScreensProps) {
  const [screen, setScreen] = useState<'log-in' | 'sign-up'>('log-in')

  return screen === 'log-in' ? (
    <LogInScreen onLoggedIn={onLoggedIn} onSignUpInstead={() => setScreen('sign-up')} />
  ) : (
    <SignUpScreen onLoggedIn={onLoggedIn} onLogInInstead={() => setScreen('log-in')} />
  )
}

export default AuthScreens
