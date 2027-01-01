// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.30;

import {Shipment} from "../src/Shipment.sol";

interface FileVm {
    function readFile(string calldata) external view returns (string memory);
    function parseJsonBool(string calldata, string calldata) external pure returns (bool);
    function parseJsonString(string calldata, string calldata) external pure returns (string memory);
    function parseJsonBytes32(string calldata, string calldata) external pure returns (bytes32);
}

contract ReplayTest {
    FileVm constant vm = FileVm(address(uint160(uint256(keccak256("hevm cheat code")))));

    function replay(string memory file, Shipment.State expected, uint256 amount) private {
        bytes32 terms = sha256(bytes(vm.readFile("../results/receipts/terms.json")));
        Shipment invoice =
            new Shipment(terms, address(this), address(1_002), block.timestamp + 1 days, block.timestamp + 2 days);
        string memory record = vm.readFile(string.concat("../results/receipts/", file, ".json"));
        bytes32 digest = sha256(bytes(record));
        bytes32 label = keccak256(bytes(vm.parseJsonString(record, ".evidence_kind")));
        Shipment.Evidence kind;
        if (label == keccak256("Observed")) {
            kind = Shipment.Evidence.Observed;
        } else if (label == keccak256("Missing")) {
            kind = Shipment.Evidence.Missing;
        } else if (label == keccak256("Uncertain")) {
            kind = Shipment.Evidence.Uncertain;
        } else {
            revert("Unknown evidence");
        }
        invoice.submit(vm.parseJsonBytes32(record, ".terms_sha256"), digest, kind, vm.parseJsonBool(record, ".breach"));
        assert(invoice.evidenceDigest() == digest);
        assert(invoice.state() == expected && invoice.credited() == amount);
    }

    function testPublishedWindowReceipts() public {
        replay("pass", Shipment.State.Paid, 100_000);
        replay("deduct", Shipment.State.Deducted, 80_000);
        replay("split", Shipment.State.Review, 80_000);
        replay("gap", Shipment.State.Review, 80_000);
    }
}
