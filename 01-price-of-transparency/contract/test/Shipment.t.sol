// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.30;

import {Shipment} from "../src/Shipment.sol";

interface Vm {
    function prank(address) external;
    function warp(uint256) external;
    function expectRevert(bytes calldata) external;
}

contract ShipmentTest {
    Vm constant vm = Vm(address(uint160(uint256(keccak256("hevm cheat code")))));
    address constant ASSESSOR = address(1_001);
    address constant REVIEWER = address(1_002);
    bytes32 constant TERMS = keccak256("terms and sensor list");
    bytes32 constant TRACE = keccak256("assessment with trace");
    bytes32 constant RULING = keccak256("review evidence and reason");
    Shipment shipment;

    function setUp() public {
        shipment = new Shipment(TERMS, ASSESSOR, REVIEWER, block.timestamp + 1 days, block.timestamp + 2 days);
    }

    function submit(Shipment.Evidence kind, bool breach) private {
        vm.prank(ASSESSOR);
        shipment.submit(TERMS, TRACE, kind, breach);
        assert(shipment.evidenceDigest() == TRACE);
    }

    function check(Shipment.State expected, uint256 amount) private view {
        assert(shipment.state() == expected && shipment.credited() == amount);
    }

    function testObservedPass() public {
        submit(Shipment.Evidence.Observed, false);
        check(Shipment.State.Paid, 100_000);
    }

    function testObservedBreachIsFinal() public {
        submit(Shipment.Evidence.Observed, true);
        check(Shipment.State.Deducted, 80_000);
        vm.expectRevert("submission closed");
        vm.prank(ASSESSOR);
        shipment.submit(TERMS, TRACE, Shipment.Evidence.Observed, false);
        vm.expectRevert("review closed");
        vm.prank(REVIEWER);
        shipment.resolve(RULING, false);
        vm.warp(shipment.reviewBy());
        vm.expectRevert("no expired decision");
        shipment.expire();
    }

    function testReviewAllInconclusiveEvidence() public {
        // Exhaust all three evidence flags, both predicted outcomes, and both rulings.
        for (uint8 i = 0; i < 12; ++i) {
            setUp();
            submit(Shipment.Evidence(1 + i / 4), i % 4 >= 2);
            check(Shipment.State.Review, 80_000);
            bool uphold = i % 2 == 1;
            vm.prank(REVIEWER);
            shipment.resolve(RULING, uphold);
            assert(shipment.rulingDigest() == RULING);
            check(uphold ? Shipment.State.Deducted : Shipment.State.Paid, uphold ? 80_000 : 100_000);
            vm.expectRevert("review closed");
            vm.prank(REVIEWER);
            shipment.resolve(RULING, !uphold);
        }
    }

    function testPrecommitAndRoles() public {
        vm.expectRevert("invalid roles");
        new Shipment(TERMS, ASSESSOR, ASSESSOR, block.timestamp + 1, block.timestamp + 2);
        vm.expectRevert("assessor only");
        shipment.submit(TERMS, TRACE, Shipment.Evidence.Observed, true);
        vm.expectRevert("invalid evidence");
        vm.prank(ASSESSOR);
        shipment.submit(RULING, TRACE, Shipment.Evidence.Observed, true);
        vm.expectRevert("invalid evidence");
        vm.prank(ASSESSOR);
        shipment.submit(TERMS, 0, Shipment.Evidence.Observed, true);
        submit(Shipment.Evidence.ModelOnly, true);
        vm.expectRevert("reviewer only");
        vm.prank(ASSESSOR);
        shipment.resolve(RULING, true);
        vm.expectRevert("missing ruling");
        vm.prank(REVIEWER);
        shipment.resolve(0, true);
    }

    function testSubmissionTimeout() public {
        vm.expectRevert("no expired decision");
        shipment.expire();
        vm.warp(shipment.submitBy());
        vm.expectRevert("submission closed");
        vm.prank(ASSESSOR);
        shipment.submit(TERMS, TRACE, Shipment.Evidence.Observed, true);
        shipment.expire();
        check(Shipment.State.Paid, 100_000);
    }

    function testReviewTimeout() public {
        submit(Shipment.Evidence.Missing, true);
        vm.warp(shipment.submitBy());
        vm.expectRevert("no expired decision");
        shipment.expire();
        vm.warp(shipment.reviewBy());
        vm.expectRevert("review closed");
        vm.prank(REVIEWER);
        shipment.resolve(RULING, true);
        shipment.expire();
        check(Shipment.State.Paid, 100_000);
    }
}
