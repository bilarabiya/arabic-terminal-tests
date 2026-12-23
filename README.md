<div dir="rtl">

# اختبارات العربية في الطرفيات

ست وخمسون حالة تبين كيف ينبغي أن تظهر العربية في الطرفية: وصل الحروف، والاتجاه، والتشكيل، والفارسية والأردية، والكلمات المقطوعة عند حافة النافذة. يستعملها من يبني طرفية ليعرف ما يعمل عنده وما لا يعمل.

لتجربة طرفيتك بالنظر، شغل هذا الأمر فيها ثم قارن بالصورة أدناه:

</div>

```sh
python3 show.py
```

<div dir="rtl">

لا يهم إن كانت الأسطر على يمين النافذة أو يسارها، المهم ترتيب الحروف ووصلها. الشرح الكامل لمن يبني طرفية في القسم الإنجليزي.

بعض الطرفيات لا ترتب العربية حتى يطلب البرنامج ذلك، فجرب معها `python3 show.py --ask`.

</div>

---

# Arabic terminal tests

56 cases that say how Arabic should appear in a terminal: joined letters, direction, diacritics, Persian and Urdu, and words cut at the edge of the window. They are for people who build terminals.

## Check by eye

Run `python3 show.py` in the terminal and compare with this picture. `python3 show.py rtl wide` shows only the cases whose names start with those words. Whether a line sits on the left or the right of the window does not matter. The small boxes in the picture are Chinese letters and an emoji missing from the fonts of that computer. The four wrap cases need a narrow window, so they are checked only by the program below.

![The cases drawn by st-arabic](images/expected.png)

Some terminals leave Arabic alone until a program asks for it. `python3 show.py --ask` asks first, with `ESC [ 8 h` and `ESC [ ? 2501 h` from [BiDi in Terminal Emulators](https://terminal-wg.pages.freedesktop.org/bidi/).

## Check with a program

```sh
python3 check.py ./your-adapter
```

An adapter is a small program that runs your layout code. It reads one case per line: the number of columns, a tab, then the text. For each it prints one line of JSON, with an entry for every row on the screen:

```json
[{"order": [2, 1, 0], "forms": ["initial", "medial", "final"]}]
```

1. Letters are counted from 0 in the order they were typed. A letter and its marks count as one. So do invisible joiners with the letter before them.
2. `order` lists the letters of the row as seen from left to right.
3. `forms` gives the shape of each letter of the row in the order typed: `isolated`, `initial`, `medial`, `final`, or `none` for anything that is not an Arabic letter which can join. A lam alef drawn as one shape still counts as a lam and an alef.

`example-adapter.py` behaves like a terminal with no Arabic support, and every case fails with it. The adapter of [st-arabic](https://github.com/saeeedhany/st-arabic) is `test/shared.c`.

## Two levels

1. **standard**, 52 cases. The answer follows from the Unicode rules for direction ([UAX 9](https://www.unicode.org/reports/tr9/)) and joining. The direction of each line comes from its first strong letter.
2. **choice**, 4 cases. Unicode does not settle these for a terminal: table columns and file names. The answers are what st-arabic does, and another terminal may reasonably differ. They do not affect the exit code.

## Results so far

1. **st-arabic**: all 56 cases, checked by program.
2. **Kitty nightly of 21 December 2026**: checked by eye, without the wrap cases. With `--ask` the order and joining are right in every standard case, but lam alef takes one box and leaves a gap inside the word. Table columns and a file name on its own follow the direction of the whole line, unlike the choices here. Without asking, letters join but the words of a sentence run from left to right.

Results for other terminals are welcome.

## Where the answers come from

`reference.py` works them out with ICU, the Unicode library used by browsers, and not with any terminal. To add a case, add a line to `inputs.tsv` and run `python3 reference.py`. It needs ICU installed on Linux. `check.py` and `show.py` need only Python.

## Not covered yet

Cursor movement, mouse selection, copying, and programs that move the cursor while drawing.

## License

MIT. See [LICENSE](LICENSE).
