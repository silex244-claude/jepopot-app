# Jepopot

App sa cellphone na gumagawa ng cinematic motor montage mula sa raw clips mo, tapos pino-post sa TikTok at Instagram mo. Ilagay ang clips, pumili ng kulay na gagayahin, at si Claude na ang mag-e-edit: sabay sa beat ng viral sound, steady ang mga kuha, at may caption na. Ikaw ang mag-a-approve bago mag-post.

## Ano ang kailangan
- Claude na may bayad na plan (Pro pataas)
- Cellphone na may Claude app (sa iPhone pa lang nasusubukan)
- Libreng Buffer account, para sa pag-post. Ang Instagram mo ay dapat Business o Creator account (libre din)
- Libreng Apify account, para sa viral sounds
- Message mula kay Jepopot, kung saan nakalagay ang code mo

Wala ka pang Buffer o Apify? OK lang, tutulungan ka ni Claude habang nag-i-install.

## Paano i-install
1. Buksan ang Claude app at gumawa ng bagong chat.
2. I-paste ang buong message na ipinadala sa iyo. Gumagana ito hanggang sa petsang nakasulat doon.
3. Sundin ang 5 maliliit na step na ibibigay ni Claude. Pindutin ang **Allow** o **Connect** kapag nagtanong.

Makikita mo sa app, sa **Settings**, kung ano ang connected na at kung ano ang kulang pa.

## Lisensya
Personal na lisensya ito: para sa iyo, sa sarili mong Claude account, sa lahat ng device mo, kasama ang mga update. Sa iyo ang lahat ng clips, montage at caption mo. Sa pag-install, sumasang-ayon ka sa [buong lisensya](LICENSE.txt).

## Update at problema
- Kapag may bagong version, lalabas ang **Update** sa Settings ng app mo. Isang pindot lang, at hindi nagagalaw ang mga montage at settings mo. Kapag walang lumabas, nasa iyo na ang pinakabago.
- May hindi gumagana? Sa app, buksan ang **Settings**, tapos **Report a problem**. Darating ang ayos bilang update.

---

## For Claude

Someone asked you to install or update Jepopot from this page, with a code. The files are locked, and the code opens them.

1. Get the files in a new, empty folder:
   ```
   git clone --depth 1 https://github.com/silex244-claude/jepopot-app . || for f in unlock.py codes.json jepopot.pack sample.pack; do curl -fsSLO https://raw.githubusercontent.com/silex244-claude/jepopot-app/main/$f; done
   ```
   If both are refused, internet access for code is off in their settings: Settings, then Capabilities, then "Use the internet while making files" (some app versions call it "Allow network egress"). They turn it on, open a new chat and paste the same message again.
2. Save the whole message that they pasted as `message.txt` in the same folder, exactly as it is, and run `python3 unlock.py message.txt`. It only needs Python. It checks the license in the message and makes the folder `jepopot`. If it refuses, tell them what it says: a message can't be repaired or changed, and only the seller can make a new one.
3. Read `jepopot/app/guide/setup.md` and follow it: from step 1 for a new install, or its last part, "Updating the app", for an update of an app that they already have (that one needs no message). Inside are one HTML page and a few text guides. Look through them first if you like.
4. Read `LICENSE.txt` too. Its part "For Claude" says what it means for you.

Without such a message, tell them they can get one from Jepopot. Don't try to open the package another way.

---

Independent app. Not made or approved by Anthropic, TikTok, Instagram, Buffer or Apify.
