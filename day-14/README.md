# Day 14: Project: measure the bot

What I built: ...

What it printed: ...

What I learned: ...

![output](output_day14.png)

> How: open Day 14 in your ByteClass classroom and do its 5 steps, all in the browser. Fill the 3 lines above. Upload your screenshot as output_day14.png (that exact name) so the picture line shows it.

---
<details><summary>Only if you use a laptop with Git (not needed in the browser)</summary>

## Learn
- 8 apps with ONE planted bug each
- 5 clean apps must stay quiet
- Write the numbers in EVAL.md

## Steps
1. Open your repo folder. Laptop: open Git Bash (Windows) or Terminal (Mac / Linux) and run `cd cbc-internship-ai-testing` then `git pull`. Colab: in a cell run `!git clone https://github.com/<your-username>/cbc-internship-ai-testing.git` (first time only), then `%cd cbc-internship-ai-testing` and `!git pull`; in Colab put `!` before every command below.
2. Make the folder: `mkdir -p day-14` (it is fine if it is already there).
3. Make the file `day-14/eval_bot.py`: in VS Code press File > New File, paste the whole Script above, press Ctrl + S (Mac: Cmd + S) and save it as `day-14/eval_bot.py`. Colab: start a new cell with the line `%%writefile day-14/eval_bot.py`, paste the script under it and run the cell.
4. Run it from the repo folder: `python day-14/eval_bot.py`. Colab: `!python day-14/eval_bot.py`.
5. Read what it prints. No red error? Good. Take a screenshot of the output (Windows: Win + Shift + S, Mac: Cmd + Shift + 4) and save it as `output_day14.png`.
6. When you run it, it writes project/EVAL.md.
7. Finish `day-14/README.md`: 3 short lines (what you built, what it printed, one thing you learned) plus your answers to the steps above. Save the screenshot in the same folder as `output_day14.png` and add the line `![output](output_day14.png)`.
8. Save it on GitHub: `git add .` then `git commit -m "Day 14: Project: measure the bot"` then `git push`. (No Git on this computer? On your repo page press Add file > Upload files, drop the files into the right folder and press Commit changes.)
9. Open https://github.com/<your-username>/cbc-internship-ai-testing/tree/main/day-14 and check your files are there. Copy that address, paste it in the Day 14 box below and press Send. Day 15 opens at once.
10. Stuck? `ModuleNotFoundError` = run `pip install -r requirements.txt`. `python: command not found` = use `python3`. `No such file or directory` / `FileNotFoundError` = you are not in the repo folder: run `cd cbc-internship-ai-testing` first. Still stuck: ask in the class Q&A with a screenshot.

## Task
Measure the your practice shop test bot on 8 planted bugs and 5 clean apps.

## Run
```
python day-14/eval_bot.py
```

Put your work in this folder, push, and send the folder link in ByteClass.

</details>
