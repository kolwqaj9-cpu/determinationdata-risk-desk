<?php

declare(strict_types=1);

namespace DeterminationData\DdrLattice;

/**
 * Hash a U.S. EIN locally and read its row out of the Determination Data lattice.
 * The identifier never leaves the process.
 */
final class DdrClient
{
    public const SALT = 'DDR-PD-2026';
    public const DEFAULT_BASE = 'https://determinationdata.com';

    private string $baseUrl;

    public function __construct(string $baseUrl = self::DEFAULT_BASE)
    {
        $this->baseUrl = rtrim($baseUrl === '' ? self::DEFAULT_BASE : $baseUrl, '/');
    }

    /** Strips every non-digit and rejects anything that is not nine digits. */
    public static function normalise(string $ein): string
    {
        $digits = preg_replace('/\D/', '', $ein) ?? '';
        if (strlen($digits) !== 9) {
            throw new \InvalidArgumentException('ddr: need nine digits');
        }
        return $digits;
    }

    /** Upper-case hex SHA-256 of the salted, zero-padded EIN. */
    public static function digest(string $ein): string
    {
        return strtoupper(hash('sha256', self::SALT . ':' . self::normalise($ein)));
    }

    /** The 20-character public token for a nine-digit EIN. */
    public static function token(string $ein): string
    {
        return strtolower(substr(self::digest($ein), 0, 20));
    }

    /** Shard path for a digest, e.g. /blind-index/verify-index/a3.json. */
    public static function shardPath(string $digest): string
    {
        return '/blind-index/verify-index/' . strtolower(substr($digest, 0, 2)) . '.json';
    }

    /**
     * Fetches the shard and returns ['token'=>..,'naics'=>..,'tier'=>..,'state'=>..] or null.
     *
     * @return array{token:string,naics:string,tier:int,state:string}|null
     */
    public function lookup(string $ein): ?array
    {
        $digest = self::digest($ein);
        $token = strtolower(substr($digest, 0, 20));
        $url = $this->baseUrl . self::shardPath($digest);

        $ctx = stream_context_create(['http' => ['timeout' => 15, 'user_agent' => 'ddr-lattice-php/0.2.0']]);
        $body = @file_get_contents($url, false, $ctx);
        if ($body === false) {
            throw new \RuntimeException('ddr: shard fetch failed for ' . $url);
        }
        $shard = json_decode($body, true, 512, JSON_THROW_ON_ERROR);
        if (!isset($shard[$token]) || !is_array($shard[$token]) || count($shard[$token]) !== 3) {
            return null;
        }
        [$naics, $tier, $state] = $shard[$token];
        return ['token' => $token, 'naics' => (string) $naics, 'tier' => (int) $tier, 'state' => (string) $state];
    }
}
