"""Original fixtures. The generated suite models reversible codec mistakes."""

from dataclasses import dataclass
import random


@dataclass(frozen=True)
class Case:
    group: str
    damaged: str
    expected: str


def corrupt(text: str, *codecs: str) -> str:
    for codec in codecs:
        text = text.encode("utf-8").decode(codec)
    return text


def generated() -> list[Case]:
    rng = random.Random(241210)
    fragments = (
        "revisão do orçamento", "informações cadastrais", "adesão à política",
        "transmissão de áudio", "edição nº 4", "município responsável",
        "licitação encerrada", "conciliação bancária", "café da manhã",
        "a página está disponível", "solicitação aprovada", "inscrição pública",
        "São João d’Aliança", "custo de € 35", "medição de 27 °C",
        "pasta «análise»", "resolução — versão final", "execução → revisão",
        "prévia • formulário", "preço: R$ 1.234,56", "itens: α, β e γ",
        "the café’s résumé", "the façade is finished", "sizes 3 × 5",
        "the £12 estimate", "the “draft” field", "ready… pending review",
        "update ⚡", "file 📄 received", "job ✅ complete", "status 🙂",
        "meeting à la carte", "a naïve comparison", "ratio ≈ 5",
    )
    wrappers = (
        "[{i}] {a}\nPróxima etapa: {b}\n",
        "row-{i};{a};München;{b}\r\n",
        "Documento {i}\n> {a}\n> {b}",
        "id={i}\tstatus={a}\tregion=São Paulo\tnote={b}",
        "Ticket {i} / {a} / {b}\n",
        "INFO {i} | {a} | {b} | 東京",
    )
    modes = {
        "mixed_cp1252": ("cp1252",),
        "mixed_latin1": ("latin1",),
        "double_cp1252": ("cp1252", "cp1252"),
        "double_latin1": ("latin1", "latin1"),
        "double_cp1252_latin1": ("cp1252", "latin1"),
        "double_latin1_cp1252": ("latin1", "cp1252"),
    }
    cases = []
    for group, codecs in modes.items():
        eligible = []
        for fragment in fragments:
            try:
                encoded = corrupt(fragment, *codecs)
            except UnicodeDecodeError:
                continue
            if encoded != fragment:
                eligible.append((fragment, encoded))
        for i in range(150):
            clean, encoded = rng.choice(eligible)
            neighbor = rng.choice(fragments)
            wrapper = rng.choice(wrappers)
            if i % 2:
                before = wrapper.format(i=i, a=neighbor, b=encoded)
                expected = wrapper.format(i=i, a=neighbor, b=clean)
            else:
                before = wrapper.format(i=i, a=encoded, b=neighbor)
                expected = wrapper.format(i=i, a=clean, b=neighbor)
            cases.append(Case(group, before, expected))
    for i in range(300):
        a, b = rng.sample(fragments, 2)
        source = rng.choice(wrappers).format(i=i, a=a, b=b)
        cases.append(Case("clean", source, source))
    return cases


def challenges() -> list[Case]:
    triples = [
        ("repair", "AÃ§Ã£o e café", "Ação e café"),
        ("repair", "OlÃ¡, JoÃ£o!", "Olá, João!"),
        ("repair", "schedule: next week â€” in person", "schedule: next week — in person"),
        ("repair", "â€œorÃ§amentoâ€\x9d", "“orçamento”"),
        ("repair", "Segue â€“ válido até amanhã", "Segue – válido até amanhã"),
        ("repair", "DÃƒÂºvida; item nÂº 3", "Dúvida; item nº 3"),
        ("repair", "origem: FranÃ§a / destino: 日本", "origem: França / destino: 日本"),
        ("repair", "Símbolo: â‚¬; total € 15", "Símbolo: €; total € 15"),
        ("repair", "Para amanhÃ£:\r\nlinha 1\r\n", "Para amanhã:\r\nlinha 1\r\n"),
        ("repair", "50 mÂ² | AndrÃ©", "50 m² | André"),
        ("repair", "status: ðŸ™‚", "status: 🙂"),
        ("repair", "â\x80\x94 item A\tideia: vocÃª", "— item A\tideia: você"),
        ("repair", "and she said â€˜yesâ€™", "and she said ‘yes’"),
        ("repair", "xÃ± / xÑ / µs", "xñ / xÑ / µs"),
        ("repair", "Ã¢â‚¬Â¢", "•"),
        ("repair", "Tipo: AÃ\x87Ã\x83O", "Tipo: AÇÃO"),
        ("repair", "visÃ£o → experiÃªncia", "visão → experiência"),
        ("repair", "Î± and Î² / already Greek: γ", "α and β / already Greek: γ"),
        ("repair", "AçÃ£o; Café; â€¦", "Ação; Café; …"),
        ("repair", "price: Â£18; VAT: 20%", "price: £18; VAT: 20%"),
        ("repair", "MÃ¼nchen \x00 São Paulo", "München \x00 São Paulo"),
        ("repair", "Â¡Hola! / ¿Qué tal?", "¡Hola! / ¿Qué tal?"),
        ("repair", "AÃ\x83Â§Ã\x83Â£o", "Ação"),
        ("repair", corrupt("update 📄", "latin1", "latin1"), "update 📄"),
    ]
    for source in (
        "", "ASCII; line one\r\nline two", "João — relatório ✓", "Ói, ÁU e ÃO",
        "東京 / 서울 / العربية", "Âç, Ã—? literal?", "A stray Ã", "«café»",
        "U+FEFF: \ufeff", "literal surrogate: \ud800", "base \x1b[32m",
        "consonant ð then a vowel", "Á²", "proper spacing:\u00a0€ 5",
    ):
        triples.append(("clean", source, source))
    for source in ("documented sample: Ã©", "literal CSV cell: Â©", "regex fragment Ã±",
                   "Ã± means this literal two-character string", "literal token â€¦"):
        triples.append(("literal", source, source))
    for source in (
        "recovered? Ol�", "truncated: â€", "overlong: À¯", "surrogate: í\xa0\x80",
        "out of range: ô\x90\x80\x80", "lost: ï¿½", "control: Â\x85",
        "layout: Â\xa0", "mixed inside scalar: â€\x94", "word joiner: â\x81\xa0",
    ):
        triples.append(("declined", source, source))
    return [Case(*triple) for triple in triples]
