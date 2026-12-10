<?php
// Common response protection. Only the public directory is served.
function securityHeaders(bool $authenticated=false): string {
    $nonce=base64_encode(random_bytes(18));
    header('X-Content-Type-Options: nosniff');
    header('Referrer-Policy: no-referrer');
    header('X-Frame-Options: DENY');
    header('Permissions-Policy: camera=(), microphone=(), geolocation=()');
    header("Content-Security-Policy: default-src 'none'; script-src 'self' 'nonce-$nonce'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; connect-src 'self'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'; object-src 'none'");
    header('X-Robots-Tag: noindex, nofollow');
    if ($authenticated) header('Cache-Control: no-store, private');
    if(getenv('ASSX_ENV')==='production') header('Strict-Transport-Security: max-age=86400');
    return $nonce;
}
