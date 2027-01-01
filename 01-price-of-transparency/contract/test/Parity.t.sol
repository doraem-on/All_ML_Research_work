// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.30;

import {Shipment} from "../src/Shipment.sol";

interface ParityVm {
    function readFile(string calldata) external view returns (string memory);
    function parseJson(string calldata, string calldata) external pure returns (bytes memory);
    function parseJsonBytes32(string calldata, string calldata) external pure returns (bytes32);
    function prank(address) external;
    function warp(uint256) external;
    function expectRevert(bytes calldata) external;
}

contract ParityTest {
    ParityVm constant vm = ParityVm(address(uint160(uint256(keccak256("hevm cheat code")))));
    event log_named_uint(string key, uint256 val);

    // Foundry decodes object fields in alphabetical order.
    struct Case {
        bool breach;
        uint256 credit;
        bytes32 digest;
        Shipment.Evidence kind;
        string record;
        Shipment.State state;
    }

    function testSQLiteParity() public {
        bytes32 terms = sha256(bytes(vm.readFile("../results/receipts/terms.json")));
        string memory fixture = vm.readFile("../results/receipts/sqlite.json");
        assert(vm.parseJsonBytes32(fixture, ".terms") == terms);
        Case[] memory cases = abi.decode(vm.parseJson(fixture, ".cases"), (Case[]));
        assert(cases.length == 467);
        uint256 createGas;
        uint256 submitGas;
        for (uint256 i = 0; i < cases.length; i++) {
            Case memory c = cases[i];
            uint256 before = gasleft();
            Shipment s =
                new Shipment(terms, address(this), address(1002), block.timestamp + 1 days, block.timestamp + 2 days);
            createGas += before - gasleft();

            before = gasleft();
            s.submit(terms, c.digest, c.kind, c.breach);
            submitGas += before - gasleft();
            assert(s.state() == c.state && s.credited() == c.credit);
            assert(s.evidenceDigest() == sha256(bytes(c.record)));
            assert(s.evidenceDigest() != sha256(bytes(string.concat(c.record, " "))));
            vm.expectRevert("submission closed");
            s.submit(terms, c.digest, c.kind, c.breach);
        }
        emit log_named_uint("Matched SQLite cases", cases.length);
        emit log_named_uint("Mean local deployment gas", createGas / cases.length);
        emit log_named_uint("Mean local submission gas", submitGas / cases.length);
    }

    function testSubmissionGuards() public {
        bytes32 terms = sha256(bytes(vm.readFile("../results/receipts/terms.json")));
        string memory fixture = vm.readFile("../results/receipts/sqlite.json");
        Case[] memory cases = abi.decode(vm.parseJson(fixture, ".cases"), (Case[]));
        uint256 end = block.timestamp + 1 days;
        Shipment[] memory pending = new Shipment[](cases.length);
        for (uint256 i = 0; i < cases.length; i++) {
            Case memory c = cases[i];
            Shipment s = new Shipment(terms, address(this), address(1002), end, end + 1 days);
            pending[i] = s;
            vm.expectRevert("assessor only");
            vm.prank(address(1003));
            s.submit(terms, c.digest, c.kind, c.breach);
            vm.expectRevert("invalid evidence");
            s.submit(0, c.digest, c.kind, c.breach);
        }
        vm.warp(end);
        for (uint256 i = 0; i < cases.length; i++) {
            Case memory c = cases[i];
            vm.expectRevert("submission closed");
            pending[i].submit(terms, c.digest, c.kind, c.breach);
        }
    }
}
