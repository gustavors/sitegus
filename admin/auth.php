<?php
/**
 * Ponte OAuth 2.0 leve para Sveltia CMS / Decap CMS com GitHub no cPanel.
 * Lê as credenciais de /home/gustavors/cms-secrets.php (fora do public_html).
 */
declare(strict_types=1);

header('X-Robots-Tag: noindex, nofollow', true);

$secretsCandidates = [
    dirname(__DIR__, 2) . '/cms-secrets.php', // /home/gustavors/cms-secrets.php
    '/home/gustavors/cms-secrets.php',
];

$loaded = false;
foreach ($secretsCandidates as $candidate) {
    if (is_readable($candidate)) {
        require_once $candidate;
        $loaded = true;
        break;
    }
}

if (!$loaded || !defined('GITHUB_CLIENT_ID') || !defined('GITHUB_CLIENT_SECRET')) {
    http_response_code(500);
    echo 'Configuracao ausente: crie /home/gustavors/cms-secrets.php com GITHUB_CLIENT_ID e GITHUB_CLIENT_SECRET.';
    exit;
}

$allowedOrigin = defined('CMS_ALLOWED_ORIGIN') ? CMS_ALLOWED_ORIGIN : 'https://gustavors.me';
$allowedUser   = defined('ALLOWED_GITHUB_USER') ? ALLOWED_GITHUB_USER : 'gustavors';
$redirectUri   = $allowedOrigin . '/admin/auth.php';

// Etapa 1: Redirecionar para autorização do GitHub
if (!isset($_GET['code'])) {
    $state = bin2hex(random_bytes(16));
    setcookie('cms_oauth_state', $state, [
        'expires'  => time() + 600,
        'path'     => '/admin/',
        'secure'   => true,
        'httponly' => true,
        'samesite' => 'Lax',
    ]);

    $params = http_build_query([
        'client_id'    => GITHUB_CLIENT_ID,
        'redirect_uri' => $redirectUri,
        'scope'        => 'repo,user',
        'state'        => $state,
    ]);

    header('Location: https://github.com/login/oauth/authorize?' . $params);
    exit;
}

// Etapa 2: Validar state e trocar code por access_token
$cookieState = $_COOKIE['cms_oauth_state'] ?? '';
$queryState  = $_GET['state'] ?? '';
setcookie('cms_oauth_state', '', ['expires' => time() - 3600, 'path' => '/admin/']);

if ($cookieState === '' || !hash_equals($cookieState, (string)$queryState)) {
    http_response_code(400);
    echo 'Estado OAuth invalido ou expirado. Feche esta janela e tente novamente.';
    exit;
}

$ch = curl_init('https://github.com/login/oauth/access_token');
curl_setopt_array($ch, [
    CURLOPT_POST           => true,
    CURLOPT_RETURNTRANSFER => true,
    CURLOPT_TIMEOUT        => 15,
    CURLOPT_HTTPHEADER     => [
        'Accept: application/json',
        'User-Agent: gustavors-sveltia-cms',
    ],
    CURLOPT_POSTFIELDS     => http_build_query([
        'client_id'     => GITHUB_CLIENT_ID,
        'client_secret' => GITHUB_CLIENT_SECRET,
        'code'          => (string)$_GET['code'],
        'redirect_uri'  => $redirectUri,
    ]),
]);
$rawResponse = curl_exec($ch);
curl_close($ch);

$data = is_string($rawResponse) ? json_decode($rawResponse, true) : null;
$token = $data['access_token'] ?? '';

if ($token === '') {
    $errMsg = $data['error_description'] ?? 'Falha ao obter token do GitHub.';
    render_post_message('error', ['message' => $errMsg], $allowedOrigin);
    exit;
}

// Verificação adicional: permitir apenas o usuário proprietário do repositório
if ($allowedUser !== '') {
    $uch = curl_init('https://api.github.com/user');
    curl_setopt_array($uch, [
        CURLOPT_RETURNTRANSFER => true,
        CURLOPT_TIMEOUT        => 10,
        CURLOPT_HTTPHEADER     => [
            'Authorization: Bearer ' . $token,
            'Accept: application/vnd.github+json',
            'User-Agent: gustavors-sveltia-cms',
        ],
    ]);
    $uRaw = curl_exec($uch);
    curl_close($uch);
    $uData = is_string($uRaw) ? json_decode($uRaw, true) : null;
    $login = strtolower((string)($uData['login'] ?? ''));

    if ($login !== strtolower($allowedUser)) {
        http_response_code(403);
        render_post_message('error', ['message' => 'Usuario GitHub nao autorizado para este painel.'], $allowedOrigin);
        exit;
    }
}

render_post_message('success', ['token' => $token, 'provider' => 'github'], $allowedOrigin);

function render_post_message(string $status, array $payload, string $origin): void
{
    $jsonPayload = json_encode($payload, JSON_UNESCAPED_SLASHES | JSON_HEX_TAG);
    $jsMessage   = json_encode("authorization:github:{$status}:{$jsonPayload}", JSON_UNESCAPED_SLASHES | JSON_HEX_TAG);
    $jsOrigin    = json_encode($origin, JSON_UNESCAPED_SLASHES | JSON_HEX_TAG);
    ?>
<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8">
  <meta name="robots" content="noindex, nofollow">
  <title>Autenticando...</title>
</head>
<body>
<script>
(function () {
  var targetOrigin = <?= $jsOrigin ?>;
  var msg = <?= $jsMessage ?>;
  function send(e) {
    var dest = (e && e.origin === targetOrigin) ? e.origin : targetOrigin;
    window.opener.postMessage(msg, dest);
    window.close();
  }
  if (window.opener) {
    window.addEventListener("message", send, false);
    window.opener.postMessage("authorizing:github", targetOrigin);
    setTimeout(function () { send(null); }, 400);
  }
})();
</script>
</body>
</html>
    <?php
}
