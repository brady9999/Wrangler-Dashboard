Run the following command to install all dependences in one command.
    pip install -r requirements.txt


Create a .env file in your directory.
    add these
        ___________________________________

        APP_SECRET_KEY=secret_key
        PASSWORD_HASH=your_hash
        TELEGRAM_TOKEN=your-token
        TELEGRAM_CHAT_ID=your-chat-id

        ___________________________________
        add your personal telegram chat id and token



In order to get a working Password. run this    !!!REMEMBER!!! change the "Password" -> "YourPassword"
    ____________________________________________________________
    python
    from werkzeug.security import generate_password_hash
    print(generate_password_hash("Password"))

    (Output should be similar)
    scrypt:32768:8:1$WpigRSjKXg3A3z3J$681db6afca47e785827274cd959d276ecde85ad9eed91a27d4d6b17efd0adb228d2037362133b03c87aa6caff4d391f23354392d0a67f8eb02be5222888cd156

    then add the hashed password to your .env file next to 'PASSWORD_HASH=' no spaces or characters inbetween it needs to be formatted like
    'PASSWORD_HASH=scrypt:32768:8:1...'
    ____________________________________________________________
