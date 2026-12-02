import sys
sys.path.insert(0,r"C:/Users/PC/affiliate-site")
import agent, motion
b={"hook":"Ton dos te remerciera, promis.","script":"Honnêtement, je déteste finir mes journées avec le cou raide. Ce support à 55€ a tout changé pour mon télétravail. Il est solide, silencieux et lève mon écran à hauteur de vue. Mais attention, il est un peu lourd. C'est l'investissement parfait pour ton domicile. Lien en bio.","caption":"Fini le mal de cou au bureau 🏡 Lien en bio","human_note":"Ton dos te remerciera, promis."}
p={"title":"Support ordinateur portable","price":"55","pros":["Très stable","Aluminium premium","Design élégant"]}
agent.tts(b["script"], r"C:/Users/PC/affiliate-site/_mv.wav")
ok=motion.render(b,p,r"C:/Users/PC/affiliate-site/_mv.wav",r"C:/Users/PC/affiliate-site/_motion_test.mp4")
print("RENDER OK:",ok)
