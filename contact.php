<?php
/*
 * EPAReady.AI form handler for Hostinger (PHP).
 * Receives the contact/booking form and newsletter sign-ups from index.html
 * and emails them to the address below. Upload next to index.html in public_html.
 */
date_default_timezone_set('Europe/London');
$TO        = 'info@epaready.ai';   // where enquiries are sent
$FROM      = 'info@epaready.ai';   // must be a mailbox on this Hostinger domain
$MAX_PER_HOUR = 8;                  // per visitor IP, to stop spam floods

header('Content-Type: application/json; charset=utf-8');
header('X-Content-Type-Options: nosniff');

function reply($code, $msg) { http_response_code($code); echo json_encode(['ok' => $code === 200, 'message' => $msg]); exit; }
function clean($s, $max = 500) { $s = trim(str_replace(["\r", "\0"], '', (string)$s)); return mb_substr($s, 0, $max); }
function oneline($s, $max = 200) { return preg_replace('/[\n\t]+/', ' ', clean($s, $max)); }

if ($_SERVER['REQUEST_METHOD'] !== 'POST') reply(405, 'Method not allowed.');

$raw  = file_get_contents('php://input');
$data = json_decode($raw, true);
if (!is_array($data)) reply(400, 'Invalid request.');

// Honeypot: real visitors never fill this hidden field
if (!empty($data['website'])) reply(200, 'Thanks.');

// Simple rate limit per IP
$ip   = $_SERVER['REMOTE_ADDR'] ?? 'unknown';
$file = sys_get_temp_dir() . '/epar_rl_' . md5($ip);
$now  = time();
$hits = array_filter(@json_decode(@file_get_contents($file), true) ?: [], fn($t) => $t > $now - 3600);
if (count($hits) >= $MAX_PER_HOUR) reply(429, 'Too many requests. Please email info@epaready.ai instead.');
$hits[] = $now; @file_put_contents($file, json_encode(array_values($hits)));

$kind  = ($data['kind'] ?? '') === 'newsletter' ? 'newsletter' : 'contact';
$email = oneline($data['email'] ?? '', 254);
if (!filter_var($email, FILTER_VALIDATE_EMAIL)) reply(422, 'Enter a valid email address.');

if ($kind === 'newsletter') {
    $subject = 'Newsletter sign-up · ' . $email;
    $body    = "New newsletter sign-up from the website.\n\nEmail: $email\nDate: " . date('j M Y H:i') . "\n";
} else {
    $name = oneline($data['name'] ?? '', 120);
    if ($name === '') reply(422, 'Enter your name.');
    if (empty($data['consent'])) reply(422, 'Please confirm you have read the privacy notice.');
    $subject = oneline($data['subject'] ?? 'Website enquiry', 150);
    $rows = is_array($data['rows'] ?? null) ? $data['rows'] : [];
    $body = "New enquiry from the EPAReady.AI website.\n\n";
    foreach (array_slice($rows, 0, 25) as $r) {
        if (!is_array($r) || count($r) < 2) continue;
        $body .= oneline($r[0], 60) . ': ' . clean($r[1], 3000) . "\n";
    }
    $body .= "\nSent: " . date('j M Y H:i') . "\n";
}

$headers = [
    'From: EPAReady.AI website <' . $FROM . '>',
    'Reply-To: ' . $email,
    'MIME-Version: 1.0',
    'Content-Type: text/plain; charset=UTF-8',
    'X-Mailer: EPAReady.AI',
];
$sent = @mail($TO, '=?UTF-8?B?' . base64_encode($subject) . '?=', $body, implode("\r\n", $headers), '-f' . $FROM);
if (!$sent) reply(500, 'We could not send your message. Please email info@epaready.ai.');
reply(200, $kind === 'newsletter' ? 'Thanks, you are signed up.' : 'Thanks, we have your request.');
