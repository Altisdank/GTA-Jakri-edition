// The three gangs that want the player: who they are, where their recruiter stands and every word that is said. gang.js runs it. A gang's name is spoken only in the line `vem`.
// Talk: m = the recruiter's line, go = next line, pick = [answer, next line], do = what it leads to: prov the trial, mot thinks it over, nej no, tat the mark, stum nothing. wide = seen from the side, back = the player's neck and back.
const THINK = ['Jag måste tänka.', 'tank'], NO = ['Nej.', 'nej'], GO = ['Jag ska gå nu.', 'nej'], WHO = ['Vilka är ni?', 'vem'], WHAT = ['Vad vill ni mig?', 'vad'], MARK = [['Ja. Gör det.', 'in'], ['Jag måste tänka.', 'senare'], ['Nej.', 'nej']];
/* in the order they get in touch. name: what the player calls the recruiter. fig: the figure (folkkropp.js). at: x, z and the way he or she faces. stand: how he or she stands (arms in folkben.js), turns: towards whoever comes near. call: what the arrow says. sms: the message. note: what is said on the screen during the trial */
export const GANGS = {
  muren: { name: 'Vaktmästaren', fig: 'varsel', at: [-111.9, 21.6, -2.013], stand: 14, call: 'Ståldörren i nordväst', sms: 'Hej. Det gäller EPA:n. Vi har inte ringt polisen. Jag står vid ståldörren i nordvästra Jakriborg.',
    note: { go: 'Två stjärnor i nittio sekunder. Lämna inte Jakriborg', half: 'Fyrtiofem sekunder kvar. Stanna i Jakriborg', won: 'Du blev kvar. Gå tillbaka till Vaktmästaren', out: 'Det gick inte den här gången. Vaktmästaren väntar vid ståldörren', left: 'Du lämnade Jakriborg. Gå tillbaka till Vaktmästaren', late: 'Midnatt. Polisen har åkt. Prata med Vaktmästaren i morgon' }, talk: {
    van: { m: 'Din kompis har ett annat märke. Jaha. Det får man väl ha. Det är dig jag frågar.', go: 'hej' },
    hej: { m: 'Du tog EPA:n. Han som äger den är sextiotvå. Jag får köra honom till jobbet nu. Så att... ja.', pick: [WHO, WHAT, GO] },
    vem: { m: 'Vi kallas Muren. Jag vet inte vem som hittade på det. Vi har nycklarna. Folk ska få bo kvar.', pick: [WHAT, ['Vad ska jag göra?', 'erb'], GO] },
    vad: { m: 'Jag är inte van vid att fråga. Men vi är för få. Och du... du blir inte rädd i första taget.', pick: [WHO, ['Vad ska jag göra?', 'erb'], GO] },
    erb: { m: 'Stanna i byn när polisen kommer. Nittio sekunder. Det låter inte mycket. Det är mycket.', pick: [['Jag gör det.', 'ja'], THINK, NO] },
    ja: { m: 'Bra. Då ringer jag dem. Var ute, inte i nån trappa. Och inte utanför byn. Det var allt.', do: 'prov' },
    tank: { m: 'Gör det. Källardörrarna här... de låses bara inifrån. Jag har frågat varför. Ingen svarar.', do: 'mot' },
    nej: { m: 'Nej. Nej, det är klart. Då hälsar vi på varandra som vanligt.', do: 'nej' },
    igen: { m: 'Jaha. Där är du. Ja, jag sa väl allt sist. Vill du?', pick: [['Jag gör det.', 'ja'], THINK, NO] },
    fast: { m: 'Det gick inte. Nej. Det gick inte för mig heller, första gången. Vi kan ta det en gång till.', pick: [['Jag gör om det.', 'ja'], THINK, NO] },
    annan: { m: 'Du har ett märke nu. Jag ser det. Då... nej, då var det inget. Gå försiktigt.', do: 'stum' },
    klar: { m: 'Du blev kvar. Jag stod här och räknade. Jag kom av mig på sextio. Men du blev kvar.', go: 'marke' },
    marke: { m: 'Det är ett märke. Halsen och ryggen. Det sitter där sen. Jag måste fråga: vill du ha det?', pick: MARK },
    in: { m: 'Titta på väggen. Jag brukar inte prata medan jag... nej. Titta på väggen bara.', do: 'tat' },
    senare: { m: 'Det är bra. Jag hade också velat tänka. Mig frågade ingen.', do: 'mot' },
    efter: { m: 'Så. Det svider i två dagar. Du har nyckel nu. Ja, inte en riktig. Men vi öppnar.', do: 'stum', back: 1 }, } },
  klockarna: { name: 'Klockaren', fig: 'aldrekvinna', at: [3675.4, -3192.1, -2.7], stand: 13, call: 'Bakom domkyrkan i Lund', sms: 'Du bär saker åt andra och frågar inte så mycket. Har du tid en stund? Bakom domkyrkan i Lund.',
    note: { go: 'Hämta väskan på bakgården vid stationen i Lund', natt: 'Midnatt. Ingen tar emot väskan nu. Kom tillbaka när det är ljust', hot: 'Skaka av dig polisen först', bag: 'Gå till Klockaren. Ingen bil, ingen cykel. Stöt inte till någon', half: 'Halvvägs. Ingen har lagt märke till dig än', won: 'Väskan är framme. Prata med Klockaren', hit: 'Nu minns någon dig. Väskan är borta. Gå till Klockaren', look: 'Du drog blickarna till dig. Väskan är borta. Gå till Klockaren', star: 'Polisen har sett dig. Väskan är borta. Gå till Klockaren', ride: 'Väskan skulle bäras till fots. Gå till Klockaren', out: 'Väskan är borta. Gå till Klockaren', late: 'Midnatt. Ingen tar emot väskan nu. Prata med Klockaren i morgon' }, talk: {
    van: { m: 'Din vän har valt ett annat hus. Är ni sams? Bra. Tiden skiljer folk åt, han behöver ingen hjälp.', go: 'hej', wide: 1 },
    hej: { m: 'Där är du. Sover du ordentligt? Jag bara undrar. Kyrkan frågar aldrig, så någon måste.', pick: [WHO, WHAT, GO], wide: 1 },
    vem: { m: 'Klockarna, säger de. Under kyrkan sover hennes äldste. Ska man väcka någon bara för att man kan?', pick: [WHAT, ['Vad behöver ni?', 'erb'], GO] },
    vad: { m: 'Jag går inte så fort längre. Tiden gick om mig någon gång på åttiotalet. Vem ska bära nu, tycker du?', pick: [WHO, ['Bära vad då?', 'erb'], GO] },
    erb: { m: 'En väska, från bakgården vid stationen hit till mig. Till fots. Kan du gå utan att stöta till någon?', pick: [['Ja, jag bär den.', 'ja'], THINK, NO] },
    ja: { m: 'Andra letar efter väskan, och de frågar alla de möter. Så vem ska minnas dig? Ingen, hoppas jag.', do: 'prov' },
    tank: { m: 'Tänk, du. Och ber någon dig röra vid stenen där nere, vill du tänka en gång till då? För min skull.', do: 'mot' },
    nej: { m: 'Nej? Ja, ja. Kyrkan har fått nej förr, och hon står kvar. Hittar du hem härifrån?', do: 'nej' },
    igen: { m: 'Se där. Hade du vägarna förbi, eller har du bestämt dig?', pick: [['Jag bär den.', 'ja'], THINK, NO], wide: 1 },
    fast: { m: 'Det var inte din dag. Tiden har fler, han är inte snål med dem. Vill du försöka igen?', pick: [['Jag försöker igen.', 'ja'], THINK, NO], wide: 1 },
    annan: { m: 'Jag ser att du har fått ett märke. Var de snälla mot dig? Då är jag nöjd. Ett räcker hela livet.', do: 'stum' },
    klar: { m: 'Jag har låtit fråga efter dig längs vägen. Ingen minns dig. Känns det ensamt? Här är det beröm.', go: 'marke', wide: 1 },
    marke: { m: 'Vi har ett märke, på halsen och på ryggen. Det följer dig längre än de flesta gör. Vill du ha det?', pick: MARK },
    in: { m: 'Blunda. Hör du kyrkan? Hon knäpper i väggarna när hon tycker om någon.', do: 'tat' },
    senare: { m: 'Det gör du rätt i. Vem har lärt dig att ha bråttom? Inte vi. Jag står här i morgon också.', do: 'mot' },
    efter: { m: 'Så. Gjorde det ont? Klockan nio varje kväll räknar vi de våra. Nu räknar vi dig också.', do: 'stum', back: 1 }, } },
  hamnradet: { name: 'Ombudet', fig: 'aldreman', at: [-4870, 1877.3, -1.57], turns: 1, call: 'Turning Torso i Malmö', sms: 'Ditt namn har kommit upp på två möten. Kom till Turning Torso i Malmö. Parkera ordentligt.',
    note: { go: 'Ta en svart bil i Lund och kör den till Turning Torso', car: 'Klockan går. Turning Torso. Bilen ska vara hel', half: 'Halva tiden har gått', won: 'Bilen är framme. Prata med Ombudet', late: 'För sent. Ta en ny svart bil i Lund', wreck: 'Bilen är skrot. Ta en ny svart bil i Lund', out: 'Bilen är borta. Ta en ny svart bil i Lund' }, talk: {
    van: { m: 'Din vän har ett annat avtal. Det stör mig inte. Jag utgår från att ni kan hålla isär sakerna.', go: 'hej', wide: 1 },
    hej: { m: 'Tack för att du kom. En del låter bli. Det blir sällan bättre av det.', pick: [WHO, WHAT, GO], wide: 1 },
    vem: { m: 'Hamnrådet. Allt som rullar eller flyter i Skåne passerar oss. Förr eller senare.', pick: [WHAT, ['Vad kostar det mig?', 'erb'], GO] },
    vad: { m: 'Du levererade en bil i trettio. Jag vill se vad du gör med en som går fortare.', pick: [WHO, ['Vad för bil?', 'erb'], GO] },
    erb: { m: 'En bil. Svart, från Lund och hit. Klockan går från att du tar den. Jag vill ha den hel.', pick: [['Jag hämtar den.', 'ja'], THINK, NO] },
    ja: { m: 'Bra. Ägaren får ersättning. Vi är inga tjuvar, vi flyttar saker.', do: 'prov' },
    tank: { m: 'Naturligtvis. Vi sitter högst upp i huset. Det är inte för utsiktens skull.', do: 'mot' },
    nej: { m: 'Det respekterar vi. Erbjudandet stryks ur protokollet. Ditt namn står kvar.', do: 'nej' },
    igen: { m: 'Ärendet ligger kvar på bordet. Vad är ditt svar?', pick: [['Jag hämtar den.', 'ja'], THINK, NO], wide: 1 },
    fast: { m: 'Bilen kom inte fram. Det finns fler bilar i Lund. Vill du fortsätta?', pick: [['Jag fortsätter.', 'ja'], THINK, NO], wide: 1 },
    annan: { m: 'Du har bundit dig hos någon annan. Vi bryter inga avtal. Vi väntar ut dem.', do: 'stum' },
    klar: { m: 'Hel, och i tid. Jag hade satt pengar på motsatsen.', go: 'marke', wide: 1 },
    marke: { m: 'De som hör till oss bär ett märke på halsen och ryggen. Det är bindande. Vill du ha det?', pick: MARK },
    in: { m: 'Ta av dig jackan. Titta på havet så länge.', do: 'tat' },
    senare: { m: 'Ta den tid du behöver. Stolen står tom så länge.', do: 'mot' },
    efter: { m: 'Välkommen. Från och med nu står det alltid en bil och väntar på dig.', do: 'stum', back: 1 }, } },
};
/* Hamnrådet's cars: x, z and the way they stand, one by each of their doors. The first is the one Ombudet stands beside */ export const WAITS = [[-4870.5, 1874.9, -1.57], [118, 149, 2.7], [3367.6, -3470.8, 1.57]];
/* somebody who turned all three down */ export const ALONE = 'Du sa nej till alla tre. Det brukar ingen göra. Vi låter dig vara.';
/* what people say as they turn round after somebody running by with the bag */ export const STARE = ['Vart ska du så fort?', 'Vem var det där?', 'Vad är det du bär på?', 'Har det hänt något?'];
