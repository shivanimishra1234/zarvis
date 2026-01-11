import datetime
from email import message
import webbrowser
from numpy import tile
import pyttsx3
import speech_recognition
import requests
from bs4 import BeautifulSoup
import os
import pyautogui
import random
from plyer import notification
from pygame import mixer
import speedtest
import threading
import time as time_module
try:
    from rapidfuzz import fuzz, process as rf_process
    HAVE_FUZZ = True
except Exception:
    HAVE_FUZZ = False

for i in range(3):
    a = input("Enter Password to open Jarvis :- ")
    pw_file = open("password.txt","r")
    pw = pw_file.read()
    pw_file.close()
    if (a==pw):
        print("WELCOME SIR ! PLZ SPEAK [WAKE UP] TO LOAD ME UP")
        break
    elif (i==2 and a!=pw):
        exit()

    elif (a!=pw):
        print("Try Again")

#from INTRO import play_gif
#play_gif

engine = pyttsx3.init("sapi5")
voices = engine.getProperty("voices")
engine.setProperty("voice", voices[0].id)
rate = engine.setProperty("rate",170)

def speak(audio):
    engine.say(audio)
    engine.runAndWait()

def takeCommand():
    r = speech_recognition.Recognizer()
    with speech_recognition.Microphone() as source:
        print("Listening.....")
        r.pause_threshold = 1
        r.energy_threshold = 300
        audio = r.listen(source,0,4)

    try:
        print("Understanding..")
        query  = r.recognize_google(audio,language='en-in')
        print(f"You Said: {query}\n")
    except Exception as e:
        print("Say that again")
        return "None"
    return query

def alarm(query):
    timehere = open("Alarmtext.txt","a")
    timehere.write(query)
    timehere.close()
    os.startfile("alarm.py")


if __name__ == "__main__":
    while True:
        query = takeCommand().lower()
        if "wake up" in query:
            from GreetMe import greetMe
            greetMe()
            push_to_talk = True
            speak("Push to talk is enabled. Press Enter then speak your command.")

            while True:
                if push_to_talk:
                    try:
                        input("Press Enter, then speak...")
                    except Exception:
                        pass
                query = takeCommand().lower()
                if "go to sleep" in query:
                    speak("Ok sir , You can call me anytime")
                    break 
                
                elif "enable push to talk" in query or "enable push-to-talk" in query or "push to talk on" in query:
                    push_to_talk = True
                    speak("Push to talk enabled. Press Enter before speaking.")

                elif "disable push to talk" in query or "disable push-to-talk" in query or "push to talk off" in query:
                    push_to_talk = False
                    speak("Push to talk disabled. I will listen continuously.")
                
                #################### JARVIS: THe Trilogy 2.0 #####################

                elif "change password" in query:
                    speak("What's the new password")
                    new_pw = input("Enter the new password\n")
                    new_password = open("password.txt","w")
                    new_password.write(new_pw)
                    new_password.close()
                    speak("Done sir")
                    speak(f"Your new password is{new_pw}")

                elif "schedule my day" in query:
                    tasks = [] #Empty list 
                    speak("Do you want to clear old tasks (Plz speak YES or NO)")
                    query = takeCommand().lower()
                    if "yes" in query:
                        file = open("tasks.txt","w")
                        file.write(f"")
                        file.close()
                        no_tasks = int(input("Enter the no. of tasks :- "))
                        i = 0
                        for i in range(no_tasks):
                            tasks.append(input("Enter the task :- "))
                            file = open("tasks.txt","a")
                            file.write(f"{i}. {tasks[i]}\n")
                            file.close()
                    elif "no" in query:
                        i = 0
                        no_tasks = int(input("Enter the no. of tasks :- "))
                        for i in range(no_tasks):
                            tasks.append(input("Enter the task :- "))
                            file = open("tasks.txt","a")
                            file.write(f"{i}. {tasks[i]}\n")
                            file.close()

                elif "show my schedule" in query:
                    file = open("tasks.txt","r")
                    content = file.read()
                    file.close()
                    mixer.init()
                    mixer.music.load("notification.mp3")
                    mixer.music.play()
                    notification.notify(
                        title = "My schedule :-",
                        message = content,
                        timeout = 15
                    )

                elif "focus mode" in query:
                    a = int(input("Are you sure that you want to enter focus mode :- [1 for YES / 2 for NO "))
                    if (a==1):
                        speak("Entering the focus mode....")
                        try:
                            # Prefer local file over hard-coded path
                            os.startfile("FocusMode.py")
                        except Exception:
                            # Fallback to explorer shell for focus
                            pyautogui.hotkey("win","d")
                        exit()

                    
                    else:
                        pass

                elif "show my focus" in query:
                    from FocusGraph import focus_graph
                    focus_graph()

                elif "translate" in query:
                    from Translator import translategl
                    query = query.replace("jarvis","")
                    query = query.replace("translate","")
                    translategl(query)

                elif "open desktop" in query or "open the desktop" in query:
                    try:
                        desktop_path = os.path.join(os.path.expanduser("~"), "Desktop")
                        if os.path.isdir(desktop_path):
                            os.startfile(desktop_path)
                        else:
                            os.system("explorer shell:desktop")
                        speak("Opening desktop")
                    except Exception as e:
                        speak("Sorry, I could not open the desktop")
                elif "show desktop" in query or "go to desktop" in query or "minimize all" in query:
                    speak("Showing desktop")
                    pyautogui.hotkey("win","d")

                # Timers: "set a timer for 5 minutes", "timer 30 seconds"
                elif "timer" in query or "set a timer" in query:
                    try:
                        import re
                        text = query
                        m = re.search(r"(\d+)\s*(second|seconds|sec|s|minute|minutes|min|m)", text)
                        if m:
                            val = int(m.group(1))
                            unit = m.group(2)
                            secs = val if unit.startswith('s') else val*60
                            def timer_done():
                                mixer.init()
                                try:
                                    mixer.music.load("notification.mp3")
                                    mixer.music.play()
                                except Exception:
                                    pass
                                speak("Timer finished")
                            threading.Timer(secs, timer_done).start()
                            speak(f"Timer set for {val} {('seconds' if secs==val else 'minutes')}")
                        else:
                            speak("Please specify the duration, like 5 minutes or 30 seconds")
                    except Exception:
                        speak("I couldn't set the timer")

                # Reminders: "remind me at 7 pm to call mom" or "remind me to drink water in 20 minutes"
                elif "remind me" in query:
                    try:
                        import re
                        text = query
                        msg = None
                        delay_secs = None
                        # in X minutes/seconds pattern
                        m = re.search(r"remind me (?:to )?(.*?) in (\d+)\s*(second|seconds|sec|s|minute|minutes|min|m)", text)
                        if m:
                            msg = m.group(1).strip()
                            val = int(m.group(2))
                            unit = m.group(3)
                            delay_secs = val if unit.startswith('s') else val*60
                        else:
                            # at HH(:MM) (am/pm) pattern, defaults to today
                            m2 = re.search(r"remind me (?:to )?(.*?) at (\d{1,2})(?::(\d{2}))?\s*(am|pm)?", text)
                            if m2:
                                msg = m2.group(1).strip()
                                hh = int(m2.group(2))
                                mm = int(m2.group(3)) if m2.group(3) else 0
                                ap = (m2.group(4) or '').lower()
                                now = datetime.datetime.now()
                                if ap == 'pm' and hh < 12:
                                    hh += 12
                                if ap == 'am' and hh == 12:
                                    hh = 0
                                target = now.replace(hour=hh, minute=mm, second=0, microsecond=0)
                                if target <= now:
                                    target += datetime.timedelta(days=1)
                                delay_secs = int((target - now).total_seconds())
                        if msg and delay_secs:
                            def remind():
                                try:
                                    notification.notify(title="Reminder", message=msg, timeout=15)
                                except Exception:
                                    pass
                                speak(f"Reminder: {msg}")
                            threading.Timer(delay_secs, remind).start()
                            speak("Reminder set")
                        else:
                            speak("Please specify what and when to remind, for example: remind me to stretch in 10 minutes")
                    except Exception:
                        speak("I couldn't set the reminder")

                # Open common folders and control panel
                elif "open downloads" in query:
                    os.startfile(os.path.join(os.path.expanduser("~"), "Downloads"))
                    speak("Opening downloads")
                elif "open documents" in query or "open my documents" in query:
                    os.startfile(os.path.join(os.path.expanduser("~"), "Documents"))
                    speak("Opening documents")
                elif "open control panel" in query:
                    os.system("control")
                    speak("Opening control panel")

                # Open/Close common apps by name
                elif "open calculator" in query:
                    os.system("start calc")
                    speak("Opening calculator")
                elif "close calculator" in query:
                    os.system("taskkill /IM CalculatorApp.exe /F >nul 2>&1")
                    speak("Closed calculator")
                elif "open notepad" in query:
                    os.system("start notepad")
                    speak("Opening notepad")
                elif "close notepad" in query:
                    os.system("taskkill /IM notepad.exe /F >nul 2>&1")
                    speak("Closed notepad")

                


                elif ("search windows for" in query) or ("start search for" in query):
                    term = query.replace("search windows for","").replace("start search for","").replace("jarvis","").strip()
                    if term:
                        pyautogui.press("super")
                        pyautogui.typewrite(term)
                        pyautogui.sleep(2)
                        pyautogui.press("enter")
                        speak(f"Searching windows for {term}")
                    else:
                        speak("Please say the search term, for example: search windows for calculator")                       
                     
                elif "internet speed" in query:
                    wifi  = speedtest.Speedtest()
                    upload_net = wifi.upload()/1048576         #Megabyte = 1024*1024 Bytes
                    download_net = wifi.download()/1048576
                    print("Wifi Upload Speed is", upload_net)
                    print("Wifi download speed is ",download_net)
                    speak(f"Wifi download speed is {download_net}")
                    speak(f"Wifi Upload speed is {upload_net}")
                    

                elif "ipl score" in query:
                    from plyer import notification  #pip install plyer
                    import requests #pip install requests
                    from bs4 import BeautifulSoup #pip install bs4
                    url = "https://www.cricbuzz.com/"
                    page = requests.get(url)
                    soup = BeautifulSoup(page.text,"html.parser")
                    team1 = soup.find_all(class_ = "cb-ovr-flo cb-hmscg-tm-nm")[0].get_text()
                    team2 = soup.find_all(class_ = "cb-ovr-flo cb-hmscg-tm-nm")[1].get_text()
                    team1_score = soup.find_all(class_ = "cb-ovr-flo")[8].get_text()
                    team2_score = soup.find_all(class_ = "cb-ovr-flo")[10].get_text()

                    a = print(f"{team1} : {team1_score}")
                    b = print(f"{team2} : {team2_score}")

                    notification.notify(
                        title = "IPL SCORE :- ",
                        message = f"{team1} : {team1_score}\n {team2} : {team2_score}",
                        timeout = 15
                    )
                
                elif "play a game" in query:
                    from game import game_play
                    game_play()

                elif "screenshot" in query:
                     import pyautogui #pip install pyautogui
                     im = pyautogui.screenshot()
                     im.save("ss.jpg")

                elif "open camera" in query or "start camera" in query:
                    try:
                        os.startfile("opencv_camera.py")
                        speak("Opening camera. Use plus and minus keys to zoom, S to save, Q to quit.")
                    except Exception:
                        speak("Unable to start camera")
                elif "click my photo" in query or "take photo" in query:
                    speak("Open the camera window and press S to save a photo")
                elif "zoom in" in query:
                    speak("Open the camera window and press plus to zoom in")
                elif "zoom out" in query:
                    speak("Open the camera window and press minus to zoom out")

                
                

                ############################################################
                elif "hello" in query:
                    speak("Hello sir, how are you ?")
                elif "i am fine" in query:
                    speak("that's great, sir")
                elif "how are you" in query:
                    speak("Perfect, sir")
                elif "thank you" in query:
                    speak("you are welcome, sir")
                
                elif "tired" in query:
                    speak("Playing your favourite songs, sir")
                    a = (1,2,3)
                    b = random.choice(a)
                    if b==1:
                        webbrowser.open("https://www.youtube.com/watch?v=E3jOYQGu1uw&t=1246s&ab_channel=scientificoder")
                    

                elif "pause" in query:
                    pyautogui.press("k")
                    speak("video paused")
                elif "play" in query:
                    pyautogui.press("k")
                    speak("video played")
                elif "mute" in query:
                    pyautogui.press("m")
                    speak("video muted")
                


                elif "volume up" in query:
                    from keyboard import volumeup
                    speak("Turning volume up,sir")
                    volumeup()
                elif "volume down" in query:
                    from keyboard import volumedown
                    speak("Turning volume down, sir")
                    volumedown()

                

                elif "google" in query:
                    from SearchNow import searchGoogle
                    searchGoogle(query)
                elif "youtube" in query:
                    from SearchNow import searchYoutube
                    searchYoutube(query)
                elif "wikipedia" in query:
                    from SearchNow import searchWikipedia
                    searchWikipedia(query)

                
                elif "news" in query:
                    from NewsRead import latestnews
                    latestnews()

                elif "calculate" in query:
                    from Calculatenumbers import WolfRamAlpha
                    from Calculatenumbers import Calc
                    query = query.replace("calculate","")
                    query = query.replace("jarvis","")
                    Calc(query)

                elif "open whatsapp" in query or "start whatsapp" in query:
                    try:
                        # Try WhatsApp Desktop app
                        os.system("start shell:AppsFolder\\5319275A.WhatsAppDesktop_cv1g1gvanyjgm!App")
                        speak("Opening WhatsApp")
                    except Exception:
                        webbrowser.open("https://web.whatsapp.com")
                        speak("Opening WhatsApp Web")
                elif "check whatsapp" in query or "check whatsapp messages" in query:
                    webbrowser.open("https://web.whatsapp.com")
                    speak("Opening WhatsApp Web. Please check the unread chats on the left sidebar.")
                elif "whatsapp" in query:
                    from Whatsapp import sendMessage
                    sendMessage()

                elif "open youtube" in query or ("youtube" in query and "search" in query):
                    q = query
                    q = q.replace("open youtube","").replace("search youtube for","").replace("youtube","").replace("jarvis","").strip()
                    if q:
                        url = "https://www.youtube.com/results?search_query=" + q.replace(" ", "+")
                    else:
                        url = "https://www.youtube.com/"
                    webbrowser.open(url)
                    speak("Opening YouTube")

                

                elif "check email" in query or "check emails" in query:
                    try:
                        import email_checker
                        days = 1
                        if "week" in query:
                            days = 7
                        elif "month" in query:
                            days = 30
                        items = email_checker.list_emails_since(days)
                        count = len(items)
                        speak(f"You have {count} emails in the last {days} days")
                        try:
                            for i, it in enumerate(items[-5:], 1):
                                print(f"{i}. {it['date']} | {it['from']} | {it['subject']}")
                        except Exception:
                            pass
                    except Exception:
                        speak("Email check is not configured. Please edit email_config.json with your IMAP settings.")

                elif "temperature" in query:
                    search = "temperature in delhi"
                    url = f"https://www.google.com/search?q={search}"
                    r  = requests.get(url)
                    data = BeautifulSoup(r.text,"html.parser")
                    temp = data.find("div", class_ = "BNeawe").text
                    speak(f"current{search} is {temp}")
                elif "weather" in query:
                    search = "temperature in delhi"
                    url = f"https://www.google.com/search?q={search}"
                    r  = requests.get(url)
                    data = BeautifulSoup(r.text,"html.parser")
                    temp = data.find("div", class_ = "BNeawe").text
                    speak(f"current{search} is {temp}")

                elif "set an alarm" in query:
                    print("input time example:- 10 and 10 and 10")
                    speak("Set the time")
                    a = input("Please tell the time :- ")
                    alarm(a)
                    speak("Done,sir")
                           
                elif "the time" in query:
                    strTime = datetime.datetime.now().strftime("%H:%M")    
                    speak(f"Sir, the time is {strTime}")
                elif "finally sleep" in query:
                    speak("Going to sleep,sir")
                    exit()

                elif "remember that" in query:
                    rememberMessage = query.replace("remember that","")
                    rememberMessage = query.replace("jarvis","")
                    speak("You told me to remember that"+rememberMessage)
                    remember = open("Remember.txt","a")
                    remember.write(rememberMessage)
                    remember.close()
                elif "what do you remember" in query or "what did you remember" in query:
                    try:
                        remember = open("Remember.txt","r")
                        data = remember.read().strip()
                        remember.close()
                        if data:
                            speak("You told me to remember that " + data)
                        else:
                            speak("You did not ask me to remember anything yet")
                    except Exception:
                        speak("I couldn't read the memory file")

                elif "lock system" in query or "lock computer" in query:
                    speak("Locking system")
                    os.system("rundll32.exe user32.dll,LockWorkStation")

                elif "shutdown system" in query or "shut down" in query:
                    speak("Are you sure you want to shutdown")
                    shutdown = input("Do you wish to shutdown your computer? (yes/no)")
                    if shutdown.strip().lower() == "yes":
                        os.system("shutdown /s /t 1")
                    else:
                        speak("Cancelled")

                elif "restart system" in query or "restart computer" in query:
                    speak("Restarting")
                    os.system("shutdown /r /t 1")

                




                


 