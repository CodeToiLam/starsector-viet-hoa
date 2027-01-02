package viethoamota;

import com.fs.starfarer.api.Global;
import org.apache.log4j.Logger;
import org.json.JSONArray;
import org.json.JSONObject;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

public final class VietHoaTranslator {

    private static final String DATA_PATH = "data/strings/ui_vi.json";
    private static final String RICH_DATA_PATH = "data/strings/java_text_vi.json";
    private static final int MAX_CACHE_SIZE = 8192;
    private static final String MISS = new String("");
    private static final Logger log = Logger.getLogger(VietHoaTranslator.class);

    private static final class PatternRule {
        final Pattern pattern;
        final String replacement;
        final String anchor;
        final String requiredPrefix;
        final boolean anchorIgnoreCase;
        final int minLength;

        PatternRule(Pattern pattern, String replacement, String anchor, String requiredPrefix, boolean anchorIgnoreCase, int minLength) {
            this.pattern = pattern;
            this.replacement = replacement;
            this.anchor = anchor;
            this.requiredPrefix = requiredPrefix;
            this.anchorIgnoreCase = anchorIgnoreCase;
            this.minLength = minLength;
        }

        boolean passPrefilter(String core) {
            if (core.length() < minLength) {
                return false;
            }
            if (requiredPrefix != null && !startsWithPrefix(core, requiredPrefix, anchorIgnoreCase)) {
                return false;
            }
            if (anchor != null) {
                return containsAnchor(core, anchor, anchorIgnoreCase);
            }
            return true;
        }
    }

    private static volatile boolean initialized = false;
    private static volatile boolean richInitialized = false;
    private static volatile Map<String, String> exactMap = Collections.emptyMap();
    private static volatile List<PatternRule> patternRules = Collections.emptyList();
    private static volatile Map<String, String> richExactMap = Collections.emptyMap();
    private static volatile List<PatternRule> richPatternRules = Collections.emptyList();

    private static final ConcurrentHashMap<String, String> UI_CACHE = new ConcurrentHashMap<>(1024);
    private static final ConcurrentHashMap<String, String> RICH_CACHE = new ConcurrentHashMap<>(2048);

    private VietHoaTranslator() {
    }

    public static synchronized void init() {
        if (!initialized || exactMap.isEmpty()) {
            try {
                JSONObject root = loadJsonWithFallback(DATA_PATH);
                if (root != null) {
                    ParsedData parsed = parseData(root);
                    exactMap = parsed.exact;
                    patternRules = parsed.patterns;
                    UI_CACHE.clear();
                    initialized = true;
                    log.info("[VietHoaMoTa] Loaded " + exactMap.size() + " exact UI strings and "
                            + patternRules.size() + " UI regex patterns ("
                            + countAnchored(patternRules) + " anchored).");
                }
            } catch (Throwable t) {
                log.warn("[VietHoaMoTa] Failed to initialize UI translator: " + t.getMessage());
            }
        }
        if (!richInitialized || richExactMap.isEmpty()) {
            try {
                JSONObject richRoot = loadJsonWithFallback(RICH_DATA_PATH);
                if (richRoot != null) {
                    ParsedData parsed = parseData(richRoot);
                    richExactMap = parsed.exact;
                    richPatternRules = parsed.patterns;
                    RICH_CACHE.clear();
                    richInitialized = true;
                    log.info("[VietHoaMoTa] Loaded " + richExactMap.size() + " exact Java prose strings and "
                            + richPatternRules.size() + " Java regex patterns ("
                            + countAnchored(richPatternRules) + " anchored).");
                }
            } catch (Throwable t) {
                log.warn("[VietHoaMoTa] Failed to initialize Java text translator: " + t.getMessage());
            }
        }
    }

    private static JSONObject loadJsonWithFallback(String relPath) throws Exception {
        JSONObject root = null;
        try {
            if (Global.getSettings() != null) {
                root = Global.getSettings().loadJSON(relPath);
            }
        } catch (Throwable ignored) {
            root = null;
        }
        if (root == null) {
            Path fallback = Paths.get("..", "mods", "VietHoaMoTa", relPath);
            if (Files.exists(fallback)) {
                String content = Files.readString(fallback, StandardCharsets.UTF_8);
                root = new JSONObject(content);
            }
        }
        return root;
    }

    public static synchronized void loadFromFile(Path jsonPath) throws Exception {
        String content = Files.readString(jsonPath, StandardCharsets.UTF_8);
        ParsedData parsed = parseData(new JSONObject(content));
        exactMap = parsed.exact;
        patternRules = parsed.patterns;
        UI_CACHE.clear();
        initialized = true;
    }

    public static synchronized void loadRichFromFile(Path jsonPath) throws Exception {
        String content = Files.readString(jsonPath, StandardCharsets.UTF_8);
        ParsedData parsed = parseData(new JSONObject(content));
        richExactMap = parsed.exact;
        richPatternRules = parsed.patterns;
        RICH_CACHE.clear();
        richInitialized = true;
    }

    public static void clearCaches() {
        UI_CACHE.clear();
        RICH_CACHE.clear();
    }

    private static final class ParsedData {
        final Map<String, String> exact;
        final List<PatternRule> patterns;

        ParsedData(Map<String, String> exact, List<PatternRule> patterns) {
            this.exact = exact;
            this.patterns = patterns;
        }
    }

    private static ParsedData parseData(JSONObject root) throws Exception {
        Map<String, String> newExact = new HashMap<>();
        List<PatternRule> newPatterns = new ArrayList<>();

        JSONObject exactObj = root.optJSONObject("exact");
        if (exactObj != null) {
            Iterator<?> keys = exactObj.keys();
            while (keys.hasNext()) {
                Object keyObj = keys.next();
                if (!(keyObj instanceof String)) {
                    continue;
                }
                String k = (String) keyObj;
                String v = exactObj.optString(k, null);
                if (v != null && !v.isEmpty()) {
                    newExact.put(k, v);
                }
            }
        }

        JSONArray patArr = root.optJSONArray("patterns");
        if (patArr != null) {
            for (int i = 0; i < patArr.length(); i++) {
                JSONObject item = patArr.optJSONObject(i);
                if (item == null) {
                    continue;
                }
                String regex = item.optString("regex", null);
                String replacement = item.optString("replacement", null);
                if (regex != null && replacement != null && !regex.isEmpty()) {
                    Pattern compiled = Pattern.compile(regex);
                    newPatterns.add(buildRule(compiled, regex, replacement));
                }
            }
        }

        return new ParsedData(
                Collections.unmodifiableMap(newExact),
                Collections.unmodifiableList(newPatterns));
    }

    /**
     * Sound literal anchor extractor: only collects top-level (depth 0) literal runs
     * that are NOT part of a top-level alternation (|) and NOT followed by an optional
     * quantifier (?, *, {0,...}). Never rejects a string that could match the regex.
     */
    private static PatternRule buildRule(Pattern compiled, String regex, String replacement) {
        boolean ignoreCase = (compiled.flags() & Pattern.CASE_INSENSITIVE) != 0;
        int len = regex.length();
        int i = 0;

        // Parse leading inline flag groups like (?i), (?s), (?is)
        while (i + 3 < len && regex.charAt(i) == '(' && regex.charAt(i + 1) == '?') {
            int j = i + 2;
            boolean flagsOnly = true;
            boolean localIgnore = false;
            while (j < len && regex.charAt(j) != ')') {
                char fc = regex.charAt(j);
                if (fc == 'i') {
                    localIgnore = true;
                } else if (fc != 's' && fc != 'm' && fc != 'x' && fc != 'd' && fc != 'u') {
                    flagsOnly = false;
                    break;
                }
                j++;
            }
            if (flagsOnly && j < len && regex.charAt(j) == ')') {
                if (localIgnore) {
                    ignoreCase = true;
                }
                i = j + 1;
            } else {
                break;
            }
        }

        // Strip leading ^ and trailing unescaped $
        boolean anchoredStart = false;
        if (i < len && regex.charAt(i) == '^') {
            anchoredStart = true;
            i++;
        }
        int end = len;
        if (end > i && regex.charAt(end - 1) == '$') {
            int bs = 0;
            for (int k = end - 2; k >= i && regex.charAt(k) == '\\'; k--) {
                bs++;
            }
            if ((bs & 1) == 0) {
                end--;
            }
        }

        String bestAnchor = null;
        String requiredPrefix = null;
        boolean prefixOpen = anchoredStart;
        StringBuilder run = new StringBuilder();
        int minLength = 0;
        int parenDepth = 0;
        boolean inCharClass = false;

        while (i < end) {
            char c = regex.charAt(i);
            if (inCharClass) {
                if (c == '\\') {
                    i += 2;
                    continue;
                }
                if (c == ']') {
                    inCharClass = false;
                }
                i++;
                continue;
            }

            if (c == '\\') {
                if (i + 1 >= end) {
                    break;
                }
                char esc = regex.charAt(i + 1);
                if (parenDepth == 0) {
                    Character lit = unescapeSimpleLiteral(esc);
                    if (lit != null) {
                        int nextIdx = i + 2;
                        if (isOptionalQuantifier(regex, nextIdx, end)) {
                            if (prefixOpen) {
                                if (run.length() >= 2) requiredPrefix = run.toString();
                                prefixOpen = false;
                            }
                            bestAnchor = flushRun(run, bestAnchor);
                            i = skipQuantifier(regex, nextIdx, end);
                            continue;
                        }
                        run.append(lit.charValue());
                        minLength++;
                        if (isMandatoryQuantifier(regex, nextIdx, end)) {
                            if (prefixOpen) {
                                if (run.length() >= 2) requiredPrefix = run.toString();
                                prefixOpen = false;
                            }
                            bestAnchor = flushRun(run, bestAnchor);
                            i = skipQuantifier(regex, nextIdx, end);
                            continue;
                        }
                        i = nextIdx;
                        continue;
                    }
                    // Escape class (\d, \s, \w, \b, unicode escape, etc.) breaks literal run
                    if (prefixOpen) {
                        if (run.length() >= 2) requiredPrefix = run.toString();
                        prefixOpen = false;
                    }
                    bestAnchor = flushRun(run, bestAnchor);
                    if (esc == 'u' && i + 5 < end) {
                        i += 6;
                    } else {
                        i += 2;
                    }
                    continue;
                }
                i += 2;
                continue;
            }

            if (c == '[') {
                if (parenDepth == 0) {
                    if (prefixOpen) {
                        if (run.length() >= 2) requiredPrefix = run.toString();
                        prefixOpen = false;
                    }
                    bestAnchor = flushRun(run, bestAnchor);
                }
                inCharClass = true;
                i++;
                if (i < end && regex.charAt(i) == '^') {
                    i++;
                }
                if (i < end && regex.charAt(i) == ']') {
                    i++;
                }
                continue;
            }

            if (c == '(') {
                if (parenDepth == 0) {
                    if (prefixOpen) {
                        if (run.length() >= 2) requiredPrefix = run.toString();
                        prefixOpen = false;
                    }
                    bestAnchor = flushRun(run, bestAnchor);
                }
                parenDepth++;
                i++;
                continue;
            }

            if (c == ')') {
                if (parenDepth > 0) {
                    parenDepth--;
                }
                i++;
                continue;
            }

            if (parenDepth > 0) {
                i++;
                continue;
            }

            // Top-level alternation makes any single literal unsound
            if (c == '|') {
                return new PatternRule(compiled, replacement, null, null, ignoreCase, 0);
            }

            // Metacharacters at depth 0 break literal runs
            if (c == '.' || c == '^' || c == '$') {
                if (prefixOpen) {
                    if (run.length() >= 2) requiredPrefix = run.toString();
                    prefixOpen = false;
                }
                bestAnchor = flushRun(run, bestAnchor);
                i++;
                continue;
            }
            if (c == '{') {
                if (prefixOpen) {
                    if (run.length() >= 2) requiredPrefix = run.toString();
                    prefixOpen = false;
                }
                bestAnchor = flushRun(run, bestAnchor);
                int close = regex.indexOf('}', i + 1);
                i = (close >= 0 && close < end) ? close + 1 : i + 1;
                continue;
            }
            if (c == '?' || c == '*' || c == '+') {
                if (prefixOpen) {
                    if (run.length() >= 2) requiredPrefix = run.toString();
                    prefixOpen = false;
                }
                bestAnchor = flushRun(run, bestAnchor);
                i++;
                continue;
            }

            // Plain literal char at depth 0
            int nextIdx = i + 1;
            if (isOptionalQuantifier(regex, nextIdx, end)) {
                if (prefixOpen) {
                    if (run.length() >= 2) requiredPrefix = run.toString();
                    prefixOpen = false;
                }
                bestAnchor = flushRun(run, bestAnchor);
                i = skipQuantifier(regex, nextIdx, end);
                continue;
            }
            run.append(c);
            minLength++;
            if (isMandatoryQuantifier(regex, nextIdx, end)) {
                if (prefixOpen) {
                    if (run.length() >= 2) requiredPrefix = run.toString();
                    prefixOpen = false;
                }
                bestAnchor = flushRun(run, bestAnchor);
                i = skipQuantifier(regex, nextIdx, end);
                continue;
            }
            i = nextIdx;
        }

        if (prefixOpen && run.length() >= 2) {
            requiredPrefix = run.toString();
        }
        bestAnchor = flushRun(run, bestAnchor);
        if (bestAnchor != null && bestAnchor.length() < 2) {
            bestAnchor = null;
        }
        if (requiredPrefix != null && requiredPrefix.equals(bestAnchor)) {
            bestAnchor = null;
        }
        return new PatternRule(compiled, replacement, bestAnchor, requiredPrefix, ignoreCase, minLength);
    }

    private static Character unescapeSimpleLiteral(char esc) {
        switch (esc) {
            case '.':
            case '(':
            case ')':
            case '+':
            case '-':
            case '[':
            case ']':
            case '{':
            case '}':
            case '^':
            case '$':
            case '|':
            case '*':
            case '?':
            case '\\':
            case '"':
            case '\'':
            case '/':
            case ':':
            case ';':
            case ',':
            case '!':
            case '%':
                return esc;
            case 'n':
                return '\n';
            case 'r':
                return '\r';
            case 't':
                return '\t';
            default:
                return null;
        }
    }

    private static boolean isOptionalQuantifier(String rx, int idx, int end) {
        if (idx >= end) {
            return false;
        }
        char q = rx.charAt(idx);
        if (q == '?' || q == '*') {
            return true;
        }
        if (q == '{') {
            int close = rx.indexOf('}', idx + 1);
            if (close > idx + 1 && close < end) {
                String body = rx.substring(idx + 1, close);
                int comma = body.indexOf(',');
                String minStr = (comma >= 0 ? body.substring(0, comma) : body).trim();
                try {
                    return Integer.parseInt(minStr) == 0;
                } catch (NumberFormatException ignored) {
                    return true;
                }
            }
        }
        return false;
    }

    private static boolean isMandatoryQuantifier(String rx, int idx, int end) {
        if (idx >= end) {
            return false;
        }
        char q = rx.charAt(idx);
        return q == '+' || q == '{';
    }

    private static int skipQuantifier(String rx, int idx, int end) {
        if (idx >= end) {
            return idx;
        }
        char q = rx.charAt(idx);
        if (q == '?' || q == '*' || q == '+') {
            idx++;
            if (idx < end && (rx.charAt(idx) == '?' || rx.charAt(idx) == '+')) {
                idx++;
            }
            return idx;
        }
        if (q == '{') {
            int close = rx.indexOf('}', idx + 1);
            if (close >= 0 && close < end) {
                idx = close + 1;
                if (idx < end && (rx.charAt(idx) == '?' || rx.charAt(idx) == '+')) {
                    idx++;
                }
                return idx;
            }
        }
        return idx;
    }

    private static String flushRun(StringBuilder run, String bestAnchor) {
        if (run.length() > 0) {
            String candidate = run.toString();
            run.setLength(0);
            if (bestAnchor == null || candidate.length() > bestAnchor.length()) {
                return candidate;
            }
        }
        return bestAnchor;
    }

    private static boolean startsWithPrefix(String haystack, String prefix, boolean ignoreCase) {
        int pLen = prefix.length();
        if (haystack.length() < pLen) {
            return false;
        }
        if (!ignoreCase) {
            return haystack.startsWith(prefix);
        }
        for (int i = 0; i < pLen; i++) {
            if (toLowerAscii(haystack.charAt(i)) != toLowerAscii(prefix.charAt(i))) {
                return false;
            }
        }
        return true;
    }

    private static boolean containsAnchor(String haystack, String needle, boolean ignoreCase) {
        if (!ignoreCase) {
            return haystack.indexOf(needle) >= 0;
        }
        int nLen = needle.length();
        int max = haystack.length() - nLen;
        if (max < 0) {
            return false;
        }
        char first = toLowerAscii(needle.charAt(0));
        for (int i = 0; i <= max; i++) {
            if (toLowerAscii(haystack.charAt(i)) != first) {
                continue;
            }
            boolean match = true;
            for (int j = 1; j < nLen; j++) {
                if (toLowerAscii(haystack.charAt(i + j)) != toLowerAscii(needle.charAt(j))) {
                    match = false;
                    break;
                }
            }
            if (match) {
                return true;
            }
        }
        return false;
    }

    private static char toLowerAscii(char c) {
        return (c >= 'A' && c <= 'Z') ? (char) (c + 32) : c;
    }

    private static boolean hasAsciiLetter(String s) {
        int len = s.length();
        for (int i = 0; i < len; i++) {
            char c = s.charAt(i);
            if ((c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z')) {
                return true;
            }
        }
        return false;
    }

    private static void cachePut(ConcurrentHashMap<String, String> cache, String key, String value) {
        if (cache.size() >= MAX_CACHE_SIZE) {
            cache.clear();
        }
        cache.put(key, value);
    }

    private static int countAnchored(List<PatternRule> rules) {
        int c = 0;
        for (int i = 0; i < rules.size(); i++) {
            if (rules.get(i).anchor != null) {
                c++;
            }
        }
        return c;
    }

    /**
     * Fast UI-only translation path (ui_vi.json: exact + ~27 anchored HUD patterns).
     * Never invokes the 447+ java_text_vi.json patterns.
     */
    public static String translate(String input) {
        if (input == null || input.isEmpty()) {
            return input;
        }
        try {
            if (!initialized || !hasAsciiLetter(input)) {
                return input;
            }
            String cached = UI_CACHE.get(input);
            if (cached != null) {
                return cached == MISS ? input : cached;
            }
            String result = lookup(input, exactMap, patternRules);
            cachePut(UI_CACHE, input, result == input ? MISS : result);
            return result;
        } catch (Throwable ignored) {
            return input;
        }
    }

    /**
     * Rich tooltip/dialog/option translation path (java_text_vi.json + ui_vi.json fallback).
     * Called only when constructing tooltips, dialog paragraphs, or option labels — never per frame.
     */
    public static String translateRich(String input) {
        if (input == null || input.isEmpty()) {
            return input;
        }
        try {
            if (!richInitialized && !initialized) {
                return input;
            }
            if (!hasAsciiLetter(input)) {
                return input;
            }
            String cached = RICH_CACHE.get(input);
            if (cached != null) {
                return cached == MISS ? input : cached;
            }

            String hit;
            if (richInitialized && !richExactMap.isEmpty()) {
                hit = lookupExact(input, richExactMap);
                if (hit != input) {
                    cachePut(RICH_CACHE, input, hit);
                    return hit;
                }
            }
            if (initialized && !exactMap.isEmpty()) {
                hit = lookupExact(input, exactMap);
                if (hit != input) {
                    cachePut(RICH_CACHE, input, hit);
                    return hit;
                }
            }
            if (richInitialized && !richPatternRules.isEmpty()) {
                hit = lookupPatterns(input, richPatternRules);
                if (hit != input) {
                    cachePut(RICH_CACHE, input, hit);
                    return hit;
                }
            }
            if (initialized && !patternRules.isEmpty()) {
                hit = lookupPatterns(input, patternRules);
                if (hit != input) {
                    cachePut(RICH_CACHE, input, hit);
                    return hit;
                }
            }
            cachePut(RICH_CACHE, input, MISS);
            return input;
        } catch (Throwable ignored) {
            return input;
        }
    }

    private static String lookup(String input, Map<String, String> map, List<PatternRule> rules) {
        if (map.isEmpty() && rules.isEmpty()) {
            return input;
        }
        String hit = lookupExact(input, map);
        if (hit != input) {
            return hit;
        }
        return lookupPatterns(input, rules);
    }

    private static String lookupExact(String input, Map<String, String> map) {
        if (map.isEmpty()) {
            return input;
        }
        String hit = map.get(input);
        if (hit != null) {
            return hit;
        }
        int len = input.length();
        int start = 0;
        while (start < len && input.charAt(start) <= ' ') {
            start++;
        }
        int end = len;
        while (end > start && input.charAt(end - 1) <= ' ') {
            end--;
        }
        if (start == end) {
            return input;
        }
        if (start > 0 || end < len) {
            String core = input.substring(start, end);
            hit = map.get(core);
            if (hit != null) {
                return input.substring(0, start) + hit + input.substring(end);
            }
        }
        return input;
    }

    private static String lookupPatterns(String input, List<PatternRule> rules) {
        if (rules.isEmpty()) {
            return input;
        }
        int len = input.length();
        int start = 0;
        while (start < len && input.charAt(start) <= ' ') {
            start++;
        }
        int end = len;
        while (end > start && input.charAt(end - 1) <= ' ') {
            end--;
        }
        if (start == end) {
            return input;
        }
        boolean hasWs = (start > 0 || end < len);
        String core = hasWs ? input.substring(start, end) : input;
        for (int i = 0; i < rules.size(); i++) {
            PatternRule rule = rules.get(i);
            if (!rule.passPrefilter(core)) {
                continue;
            }
            Matcher m = rule.pattern.matcher(core);
            if (m.matches()) {
                String replaced = m.replaceFirst(rule.replacement);
                if (hasWs) {
                    return input.substring(0, start) + replaced + input.substring(end);
                }
                return replaced;
            }
        }
        return input;
    }

    public static int getExactCount() {
        return exactMap.size();
    }

    public static int getPatternCount() {
        return patternRules.size();
    }

    public static int getRichExactCount() {
        return richExactMap.size();
    }

    public static int getRichPatternCount() {
        return richPatternRules.size();
    }

    public static int getAnchoredUiPatternCount() {
        return countAnchored(patternRules);
    }

    public static int getAnchoredRichPatternCount() {
        return countAnchored(richPatternRules);
    }
}
