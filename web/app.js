import { LANGUAGES, MESSAGES } from "./messages.js";

// The pipeline wrote these two files. This page only shows them.
const [results, rehearsals] = await Promise.all(
  ["results.json", "rehearsals.json"].map((file) => fetch(file).then((reply) => reply.json())),
);

const LOCALES = { es: "es-MX", pt: "pt-BR", zh: "zh-Hans" };
let language = pickLanguage();
let chosenGroup = "time_lost";
let chosenDamage = rehearsals[0].damage;

const $ = (id) => document.getElementById(id);
const locale = () => LOCALES[language] ?? language;
const number = (value) => value.toLocaleString(locale());
const percent = (part) =>
  part.toLocaleString(locale(), { style: "percent", minimumFractionDigits: 1, maximumFractionDigits: 1 });
const text = (key, values = {}) => MESSAGES[language][key].replace(/\{(\w+)\}/g, (_, name) => values[name]);

function pickLanguage() {
  const wanted = new URLSearchParams(location.search).get("lang") ?? localStorage.getItem("language");
  return wanted in LANGUAGES ? wanted : "en";
}

/** Creates an element. Strings become text, never HTML. */
function make(tag, attributes = {}, ...children) {
  const element = document.createElement(tag);
  for (const [name, value] of Object.entries(attributes)) element.setAttribute(name, value);
  element.append(...children.flat());
  return element;
}

function table(caption, heads, rows) {
  return make(
    "table",
    {},
    caption ? [make("caption", {}, caption)] : [],
    make(
      "thead",
      {},
      make(
        "tr",
        {},
        heads.map((head) => (head ? make("th", { scope: "col" }, head) : make("td"))),
      ),
    ),
    make(
      "tbody",
      {},
      rows.map((cells) => make("tr", {}, cells)),
    ),
  );
}

function showWhy() {
  const rows = ["stays", "adoptions", "left_before_arriving"].map((key) => [
    make("th", { scope: "row" }, text(key)),
    make("td", {}, number(results.careless[key])),
    make("td", { class: "right" }, number(results.careful[key])),
  ]);
  $("why").replaceChildren(table("", ["", text("careless"), text("careful")], rows));
  $("why-note").textContent = text("whyNote", {
    arrivals: number(results.rows.arrivals),
    adoptions: number(results.rows.adoptions),
  });
}

function showRows() {
  const { arrivals, departures, corrected, set_aside } = results.rows;
  const total = arrivals + departures;
  const parts = [
    ["used", total - corrected - set_aside],
    ["corrected", corrected],
    ["aside", set_aside],
  ];
  $("rows-text").textContent = text("rowsText", { total: number(total) });
  $("bar").replaceChildren(
    ...parts.map(([name, rows]) => make("span", { style: `flex: ${rows}; background: var(--${name})` })),
  );
  $("totals").replaceChildren(
    ...parts.map(([name, rows]) =>
      make(
        "li",
        { style: `--color: var(--${name})` },
        `${text(name)}: `,
        make("strong", {}, number(rows)),
        ` (${percent(rows / total)})`,
      ),
    ),
  );

  const button = (name, rows) => {
    const element = make(
      "button",
      { "aria-pressed": name === chosenGroup },
      make("span", {}, text(name)),
      make("span", {}, number(rows)),
    );
    element.addEventListener("click", () => {
      chosenGroup = name;
      showRows();
      [...$("groups").children].find((child) => child.ariaPressed === "true").focus();
    });
    return element;
  };
  $("groups").replaceChildren(
    make("h3", {}, text("corrected")),
    ...results.changes.map((group) => button(group.rule, group.rows)),
    make("h3", {}, text("aside")),
    ...results.set_aside.map((group) => button(group.reason, group.rows)),
  );
  showExamples();
}

function showExamples() {
  const change = results.changes.find((group) => group.rule === chosenGroup);
  const reason = results.set_aside.find((group) => group.reason === chosenGroup);
  const raw = (value) => make("code", {}, value ?? text("empty"));
  $("examples").replaceChildren(
    make("h3", {}, text(chosenGroup)),
    make("p", {}, text(`${chosenGroup}_why`)),
    ...(change
      ? [
          table(
            text("examples"),
            [text("row"), text("before"), text("after")],
            change.examples.map((example) => [
              make("td", {}, number(example.row)),
              make("td", {}, raw(example.before)),
              make("td", {}, raw(example.after)),
            ]),
          ),
        ]
      : reason.examples.map((example) =>
          table(
            text("animal", { id: example.animal_id }),
            [text("event"), text("date"), text("fate")],
            example.history.map((event) => [
              make("td", {}, `${text(event.file)}: `, raw(event.what)),
              make("td", {}, raw(event.datetime.slice(0, 16).replace("T", " "))),
              event.reason ? make("td", { class: "aside" }, text(event.reason)) : make("td", {}, text("kept")),
            ]),
          ),
        )),
  );
}

function showDamage() {
  $("damage").replaceChildren(
    ...rehearsals.map(({ damage }) => {
      const element = make("button", { "aria-pressed": damage === chosenDamage }, text(damage));
      element.addEventListener("click", () => {
        chosenDamage = damage;
        showDamage();
        [...$("damage").children].find((child) => child.ariaPressed === "true").focus();
      });
      return element;
    }),
  );
  const [failure] = rehearsals.find(({ damage }) => damage === chosenDamage).failures;
  $("stopped").replaceChildren(
    make("p", {}, make("strong", {}, text("stopped"))),
    make("p", {}, text(`check_${failure.check}`)),
    make("p", {}, `${text("found")} `, make("code", {}, failure.example)),
  );
}

function showAnswers() {
  $("answers").replaceChildren(
    ...["Dog", "Cat"].map((animal) => {
      const endings = results.outcomes.filter((row) => row.animal_type === animal && row.ending !== "other");
      const total = results.outcomes
        .filter((row) => row.animal_type === animal)
        .reduce((sum, row) => sum + row.stays, 0);
      const most = endings[0].stays;
      const waits = results.waits.filter((row) => row.animal_type === animal);
      return make(
        "div",
        {},
        make("h3", {}, text(animal, { stays: number(total) })),
        make(
          "div",
          { class: "bars" },
          endings.flatMap(({ ending, stays }) => [
            make("span", {}, text(ending)),
            make("i", { style: `width: ${(100 * stays) / most}%`, title: number(stays) }),
            make("b", {}, percent(stays / total)),
          ]),
        ),
        table(
          text("waits"),
          [text("age"), text("days")],
          ["young", "adult", "old"].map((age) => [
            make("td", {}, text(age)),
            make("td", {}, number(waits.find((row) => row.age === age).days)),
          ]),
        ),
      );
    }),
  );
}

function show() {
  document.documentElement.lang = locale();
  for (const element of document.querySelectorAll("[data-text]")) element.textContent = text(element.dataset.text);
  for (const element of document.querySelectorAll("[data-label]"))
    element.setAttribute("aria-label", text(element.dataset.label));
  showWhy();
  showRows();
  showDamage();
  showAnswers();
}

$("language").append(...Object.entries(LANGUAGES).map(([code, name]) => new Option(name, code)));
$("language").value = language;
$("language").addEventListener("change", (event) => {
  language = event.target.value;
  localStorage.setItem("language", language);
  const address = new URL(location.href);
  address.searchParams.set("lang", language);
  history.replaceState(null, "", address);
  show();
});
show();
